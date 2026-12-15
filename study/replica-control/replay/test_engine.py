import unittest

from engine import Config, Request, episode, from_tape, replica_target


def run(minutes, targets, *, ready=0, **overrides):
    return episode(
        minutes=len(minutes),
        arrivals=minutes.__getitem__,
        policy=from_tape(targets),
        config=Config(initial_ready=ready, **overrides),
    )


class ClosedLoopTests(unittest.TestCase):
    def test_idle_gb_seconds(self):
        result = run([[]], [1], ready=1)
        self.assertEqual(result.cold_starts, 0)
        self.assertEqual(result.wasted_gb_seconds, 60)
        self.assertEqual(result.requests, 0)

    def test_single_reactive_start(self):
        result = run([[Request(1000, 4000)]], [0], startup_ms=2000)
        self.assertEqual(result.cold_starts, 1)
        self.assertEqual(result.wasted_gb_seconds, 55)
        self.assertEqual(result.latencies_ms, [6000])
        self.assertEqual(result.busy_pod_ms, 4000)

    def test_two_simultaneous_arrivals_at_cap_and_fifo(self):
        result = run([[Request(0, 1000), Request(0, 3000)]], [0], cap=1, startup_ms=1000)
        self.assertEqual(result.latencies_ms, [2000, 5000])
        self.assertEqual(result.queued_ms, 3000)
        self.assertEqual(result.cold_starts, 1)
        self.assertEqual(result.requests, 2)

    def test_downscale_keeps_busy_pod_and_drains(self):
        result = run([[Request(59000, 70000)], []], [1, 0], ready=1)
        self.assertEqual(result.requests, 1)
        self.assertEqual(result.latencies_ms, [70000])
        self.assertEqual(result.ticks[1].observation.busy, 1)
        self.assertEqual(result.terminal_ms, 9000)
        self.assertEqual(result.terminal_busy_pod_ms, 9000)
        self.assertEqual(result.wasted_gb_seconds, 59)

    def test_building_capacity_billed_through_terminal(self):
        result = run([[]], [1], startup_ms=62000)
        self.assertEqual(result.terminal_wasted_gb_seconds, 2)
        self.assertEqual(result.wasted_gb_seconds, 62)
        self.assertEqual(result.cold_starts, 0)

    def test_arrival_on_tick_is_hidden_and_tape_matches(self):
        minutes = [[Request(0, 60000)], [Request(60000, 1000)]]
        observed = []

        def policy(snapshot):
            observed.append(snapshot)
            return snapshot.previous_arrivals

        original = episode(2, minutes.__getitem__, policy, Config(initial_ready=1, startup_ms=0))
        duplicate = run(minutes, [tick.requested for tick in original.ticks], ready=1, startup_ms=0)
        self.assertEqual(original, duplicate)
        self.assertEqual([s.previous_arrivals for s in observed], [0, 1])
        self.assertEqual([s.busy for s in observed], [0, 1])
        self.assertEqual([s.available_at_ms for s in observed], [0, 60000])

    def test_action_reads_before_arrivals_and_is_prefix_invariant(self):
        def first(future):
            actions = []

            def arrivals(i):
                self.assertEqual(len(actions), i + 1)
                return [Request(1000, 1000)] if i == 0 else future

            def act(snapshot):
                actions.append(snapshot)
                return snapshot.previous_arrivals

            return episode(2, arrivals, act, Config()).ticks

        self.assertEqual(first([]), first([Request(60000, 120000)]))

    def test_limits_apply_to_both_paths(self):
        result = run([[], [], []], [8, 8, 0], cap=3, ramp=1, min_scale=1)
        self.assertEqual([tick.applied for tick in result.ticks], [1, 2, 1])

    def test_forecast_rounding_at_author_threshold(self):
        self.assertEqual([replica_target(x) for x in [-3, 0, 0.0000079, 0.000008, 1, 1.001]], [0, 0, 0, 1, 1, 2])

    def test_rejects_late_arrival_and_infeasible_capacity(self):
        with self.assertRaises(ValueError):
            run([[] , [Request(59999, 1000)]], [0, 0])
        with self.assertRaises(ValueError):
            run([[]], [0], cap=0)


if __name__ == "__main__":
    unittest.main()
