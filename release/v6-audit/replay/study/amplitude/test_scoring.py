"""Numerical behavior checks for the production scorer."""
import numpy as np
import pandas as pd

from run_study import apply_policy, loss_cube


def test_anchor_and_endpoint_swap():
    raw = pd.DataFrame({"anchor": [8., 7.], "sign": [1., -1.]})
    frozen = {"normalizer": 2., "final": 0.}
    assert np.array_equal(apply_policy(raw, "sign", frozen), raw[["anchor"]].to_numpy())
    pred = apply_policy(raw, "sign", {"normalizer": 2., "final": 0.4})
    labels = np.array([[6., 10.], [8., 5.]])
    np.testing.assert_allclose(pred[:, 0], [8.2, 6.8])
    assert np.array_equal(loss_cube(pred, labels[..., ::-1]), loss_cube(pred, labels)[..., ::-1])


def test_oracle_scoring():
    novel = np.linspace(-6, 6, 12001)
    masses = np.array([0.1, 2.])
    d = np.array([0.1, np.sqrt(1.19)])
    anchor = np.zeros((len(novel) * 2, 1))
    pred = np.tile(d, len(novel)).reshape(-1, 1)
    targets = np.column_stack([np.tile(masses, len(novel)), np.repeat(novel, 2)])
    gains = (loss_cube(anchor, targets) - loss_cube(pred, targets)).mean(axis=(0, 1, 2))
    np.testing.assert_allclose(gains, [d.mean(), -0.05], atol=2e-5, rtol=0)


if __name__ == "__main__":
    test_anchor_and_endpoint_swap()
    test_oracle_scoring()
    print("Anchor fallback, endpoint swap and oracle scoring passed")
