"""Run the lecture layout regression checks in a clean temporary project."""

from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import fitz

from check_lecture import check_log, check_pdf, check_printed_numbers, header_overlap, review_lines


class LectureTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.assets = Path(__file__).resolve().parents[1] / 'assets'
        shutil.copy2(self.assets / 'lecture.sty', self.root)

    def compile_tex(self, source, expect_failure=False):
        (self.root / 'test.tex').write_text(source, encoding='utf-8')
        result = subprocess.run(
            ['latexmk', '-norc', '-xelatex', '-interaction=nonstopmode',
             '-halt-on-error', 'test.tex'], cwd=self.root, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, errors='replace', timeout=120)
        if expect_failure:
            self.assertNotEqual(result.returncode, 0)
            return result.stdout
        self.assertEqual(result.returncode, 0, result.stdout[-1600:])
        errors, _ = check_log(self.root / 'test.log')
        self.assertEqual(errors, [])
        return self.root / 'test.pdf'

    def test_header_and_printed_numbers(self):
        source = r"""
\documentclass[12pt,oneside,openany,fontset=fandol]{ctexbook}
\usepackage{lecture}
\title{量子信息与多体物理中的开放系统动力学专题讲义}
\begin{document}
\chapter{马尔可夫近似下的密度矩阵演化与退相干过程}
\newpage
\begin{LectureExample}[原稿题][1.2]\label{a}\label{alias}求本征值。\end{LectureExample}
\begin{LectureExample}[补充题]\label{b}求本征矢。\end{LectureExample}
比较例题\ref{a}与例题\ref{b}。
\begin{LectureDefinition}[不同类型][1.2]\label{d}定义。\end{LectureDefinition}
\chapter{下一章}
\begin{LectureExample}[新章][1.2]\label{c}跨章保留原号。\end{LectureExample}
\end{document}
"""
        pdf = self.compile_tex(source)
        self.assertEqual(check_pdf(pdf, 'screen')[0], [])
        with fitz.open(pdf) as doc:
            text = ''.join(doc[1].get_text().split())
            self.assertIn('密度矩阵演化与退相干过程', text)
            self.assertNotIn('量子信息与多体物理', text)
            self.assertIn('比较例题1.2与例题1.3。', text)
            links = doc[1].get_links()
            self.assertEqual(len(links), 2)
            self.assertNotEqual(links[0]['to'], links[1]['to'])
        failure = self.compile_tex(source.replace('[补充题]', '[补充题][1.2]'), True)
        self.assertIn('Duplicate lectureexample number', failure)

    def test_print_and_screen(self):
        source = (self.assets / 'main.tex').read_text(encoding='utf-8')
        pdf = self.compile_tex(source.replace(r'\usepackage{lecture}', r'\usepackage[print]{lecture}'))
        self.assertEqual(check_pdf(pdf, 'print')[0], [])
        self.assertTrue(check_pdf(pdf, 'screen')[0])

    def test_legacy_and_optional_hints(self):
        aux = self.root / 'test.aux'
        aux.write_text(r"""\newlabel{a}{{1.2}{1}{题目}{lectureexample.1.1}{}}
\newlabel{alias}{{1.2}{1}{题目}{lectureexample.1.1}{}}
\newlabel{b}{{1.2}{2}{题目}{lectureexample.1.2}{}}
""", encoding='utf-8')
        self.assertEqual(len(check_printed_numbers(aux)), 1)
        lines = [((60, 34, 323, 46), '讲义名称'), ((297, 34, 535, 46), '本节名称')]
        self.assertAlmostEqual(header_overlap(lines, 595), 26)
        lines = [((83, 62, 535, 74), '光在波导内传播的电磁'), ((60, 82, 84, 94), '波。')]
        self.assertTrue(review_lines(lines, 842, 2, False)[0])
        self.assertFalse(review_lines(lines[-1:], 842, 2, False)[0])
        _, split = review_lines([((74, 750, 500, 762), '□ 第五问')], 842, 2, False)
        self.assertTrue(review_lines([((74, 64, 510, 76), '□ 第六问')], 842, 3, split)[0])


if __name__ == '__main__':
    unittest.main()
