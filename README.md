# gamma-correlation-lab

# Abstract
This repository contains the data and the results of our experiment paper in witch we studied the cobalt 60 gamma correlation and the energy spectra of it with na22. the repository includes our raw data and the scripts used on it to produce our results and figs for our paper.

# Na_spectra.mcs
the raw data of Na emission spectrum.

# cobalt_spectra.mca
the raw data of Na emission spectrum.

# plot_Na22_Co60_spectra.py
python scripts that plot Na and cobalt 60 spectrum(fig 2 in or articlle)
gets as parameters cobalt_spectra.mca and Na_spectra.mcs files.

# Na22_Co60_spectra_keV.pdf
the ploted spectrum of Na22 and cobalt60 output of plot_Na22_Co60_spectra.py script, fig 2 in the article.

# BEta corelation.xlsx
raw data of the beta annihilation of Na 22

# beta correlation analys.xlsx
analyzed data of the beta annihilation of Na 22 used to plot fig 3 in the article

# beta annihillation gaussian fit.pdf
fig 3 of the article the plotted gaussian fit of beta annihilation from  beta correlation analys.xlsx data.

# cobalt gamma data.xlsx

raw data of cobalt60 gamma correlation measurements.

# cobalt normalized analysis.xlsx

normalized data of the cobalt gamma correlation, used to plot cobalt W.pdf.

# cobalt W.pdf

fig 4 in the article, plotted fit of the Normalized coincidence rate of the gamma correlation from cobalt normalized analysis.xlsx data.

# LabA_data_processing_(3).ipynb
python notebook used to produce beta annihillation gaussian fit.pdf and cobalt W.pdf (fig 3 and 4 in the article) with the corresponding data files beta correlation analys.xlsx and cobalt normalized analysis.xlsx. explicated instruction of how to produce the graph and to use the notebook are written in the notebook it self. note: we used the W_gamma function to plot the Normalized coincidence rate of the gamma correlation from cobalt and the gaussian function to plot the beta annihilation graph.
