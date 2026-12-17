# Is the normalization offset introduced during preprocessing?

17 December 2026. The [normalization check](evidence-scale-sensitivity.md)
flagged 87 of 400 cloudy spectra, with no flags for 80 clear spectra. Keep
the physical interpretation of all cloudy settings on hold. Freeze before
reading any original cloudy spectrum or normalizing any spectrum.

For each cloud setting take the highest and lowest integrated-to-nominal
flux ratios and two fixed coordinates (1300 K, log g 5.5 and 1800 K,
log g 4.5), removing duplicate nodes. Fetch these spectra from the original
Diamondback release. Check wavelength and flux units, full integrated
surface flux and all eight photon-weighted bands against the corresponding
species archive. Report differences relative to the originals, with no
renormalization. A one percent discrepancy in either diagnostic prevents
a claim of preprocessing agreement for that node. This is a targeted
comparison, not validation of the grid. Check all solar Bobcat spectra
between 900 and 2400 K and log g 3.5 to 5.5 from the same species archive
against σT⁴. Retain all exceptions.

Separately repeat the [transfer test](evidence-atmosphere-transfer.md)
for clear and all five cloud settings with every input surface spectrum
rescaled by σT⁴ divided by its integrated flux before band integration
and interpolation. Keep the fits, draws and diagnostic fixed. This changes
the generator for a sensitivity check. It cannot establish that either
normalization is physically correct. Keep the raw results and never select
a normalization based on recovery. End this audit with a hold on any
physical interpretation until an independent check of the absolute
spectral scale is available.
