"""Check historical source receipts and the numerical rows in two released PDFs.

Run with Python 3 and PyMuPDF. Pass a clean build directory as the sole argument.
The default rechecks the archived correction. The output is a JSON receipt on stdout.
"""
import hashlib
import json
import re
import sys
import tempfile
import unicodedata
import zipfile
from fractions import Fraction
from pathlib import Path

import fitz


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ULTRA = ROOT / 'results/colab-ultra-v1'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def normalized(pdf):
    raw = unicodedata.normalize('NFKC', ' '.join(page.get_text() for page in pdf))
    return ' '.join(raw.replace('\u2212', '-').replace('\u2013', '-').split())


def signed(number):
    return f'{round(number, 3) or 0:+.3f}'


def check_student_rows(text, regimes):
    matched = []
    for regime, data in regimes.items():
        for method, score in data['scores_vs_local_only'].items():
            aba, abc = score['first_ABA'], score['first_ABC']
            scale = data['locked_scales'].get(method, 0 if method == 'local_only' else 1)
            words = [f'{scale:.3f}', f"{aba['mae']:.3f}", f"({aba['seed_mae_sd']:.3f})"]
            if method == 'local_only':
                words += ['-', '-']
                verdict = 'Base'
            else:
                for item in (aba, abc):
                    lo, hi = item['ci95']
                    words += [signed(item['delta']), f'[{signed(lo)},', f'{signed(hi)}]']
                if method == 'two_slot_lookup_full':
                    verdict = 'Ref.'
                else:
                    passed = (aba['delta'] <= -.2 and aba['ci95'][1] < 0
                              and max(aba['by_seed_delta']) < 0 and abc['ci95'][1] <= .05)
                    assert passed == data['gates_vs_local_only'][method]['joint_pass']
                    verdict = 'Pass' if passed else 'Fail'
            gap = data['first_ABA_pair_gaps'][method]
            value = 0 if abs(gap['mean_gap']) < 1e-6 else gap['mean_gap']
            words += [f'{value:.2f}', f"({100*gap['order_accuracy']:.0f}%)", verdict]
            row = ' '.join(words)
            assert row in text, (regime, method, row)
            matched.append(f'{regime}:{method}')
    return matched


def check_published_summaries(pdf):
    text = normalized(pdf)
    regimes = load(ULTRA / 'result.json')['regimes']
    matched = check_student_rows(text, regimes)
    for name, result in load(ULTRA / 'teacher_comparison.json').items():
        columns = []
        for key, digits, factor, suffix in (
            ('first_ABA_long_mae', 3, 1, ''), ('mean_pair_gap', 2, 1, ''),
            ('pair_order_accuracy', 1, 100, '%'), ('shift_signed_amplitude_corr', 3, 1, ''),
        ):
            zs, lo = (result[method][key] * factor for method in ('cal_zeroshot', 'cal_lora'))
            columns.append(f'{zs:.{digits}f}{suffix} →{lo:.{digits}f}{suffix}')
        assert ' '.join(columns) in text, (name, columns)
        matched.append(f'teacher:{name}')
    tirex = load(ULTRA / 'windows_vs_colab_tirex2.json')['comparison']
    for key in ('windows_bs8_mase', 'colab_bs512_mase', 'published_mase', 'colab_minus_published_mase'):
        assert f'{tirex[key]:.6f}' in text, key
        matched.append(f'TiRex:{key}')
    for regime, data in regimes.items():
        comparisons = ['two_slot_lookup_cal']
        if regime == 'bursty_duty':
            comparisons.append('lora_decoupled_shift_s12')
        for other in comparisons:
            contrast = data['head_to_head']['lora_decoupled_shift_s4_minus_' + other]['first_ABA']
            for value in (contrast['delta'], *contrast['ci95']):
                assert f'{value:.4f}' in text, (regime, other, value)
            matched.append(f'{regime}:S4_minus_{other}')
    return matched


def main(build):
    original = HERE / 'original-paper-2026-12-04.zip'
    with zipfile.ZipFile(original) as archive:
        hashes = {name: hashlib.sha256(archive.read(name)).hexdigest() for name in archive.namelist()}
        original_pdf = fitz.open(stream=archive.read('manuscript.pdf'), filetype='pdf')
    assert len(original_pdf) == 13
    pdf = fitz.open(build / 'manuscript.pdf')
    claims = {k: check_published_summaries(doc) for k, doc in [('original', original_pdf), ('revised', pdf)]}
    corrected = normalized(pdf)
    assert 'BF16' not in corrected and 'LTT' not in corrected
    assert Fraction(6**3 - 2**3, 3*(6-2)*12) == Fraction(13, 9)
    receipt_path = ULTRA / 'colab_compute_receipt.json'
    receipt = load(receipt_path)
    for name, expected in receipt['sha256'].items():
        assert digest(ROOT / name) == expected, name
    log = (build / 'manuscript.log').read_text(errors='replace')
    assert not re.search(r'^(?:!|Overfull |Underfull |LaTeX Warning:.*undefined)', log, re.M)
    min_font = min(span['size'] for page in pdf for b in page.get_text('dict')['blocks'] if 'lines' in b
                   for line in b['lines'] for span in line['spans'] if span['text'].strip())
    return {
        'original_archive': digest(original), 'original_members': hashes, 'original_pages': len(original_pdf),
        'revised_pages': len(pdf), 'revised_build_files': {p.name: digest(p) for p in sorted(build.iterdir())
                                                          if p.suffix in ('.pdf', '.tex', '.log', '.sty')},
        'revised_generator_sha256': digest(build / 'build_tables.py'),
        'historical_receipt_sha256': digest(receipt_path), 'receipt_entries_checked': receipt['sha256'],
        'original_and_revised_published_rows_or_contrasts_checked': claims, 'minimum_font_pt': min_font,
        'overfull_underfull_undefined_reference_log_hits': 0,
    }


if __name__ == '__main__':
    if len(sys.argv) == 2:
        receipt = main(Path(sys.argv[1]))
    elif len(sys.argv) == 1:
        with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(HERE / 'corrected-before-transfer-pilot.zip') as arc:
            for name in arc.namelist():
                if Path(name).name != name:
                    raise ValueError('Expected flat paper archive')
                (Path(tmp) / name).write_bytes(arc.read(name))
            receipt = main(Path(tmp))
    else:
        raise SystemExit('Usage: verify.py [paper-build-directory]')
    print(json.dumps(receipt, indent=2))
