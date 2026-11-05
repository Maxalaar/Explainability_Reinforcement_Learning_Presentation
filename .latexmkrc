#!/usr/bin/env perl
# `latexmk main.tex` compiles with lualatex, without stopping on errors, and
# puts the build files and the PDF in build/.
$pdf_mode = 4;
$lualatex = 'lualatex -interaction=nonstopmode -synctex=1 %O %S';
$out_dir = 'build';

# PlotNeuralNet styles (styles/plotneuralnet/*.sty) are loaded by name, so
# their folder is added to the TeX search path.
ensure_path('TEXINPUTS', './styles/plotneuralnet//');
