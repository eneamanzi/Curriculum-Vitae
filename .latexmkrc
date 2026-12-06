# Cartella dove vanno i file ausiliari (.aux, .log, .fls, .synctex.gz, ecc.)
$aux_dir = '.temp';

# Il PDF finale resta nella root del progetto (richiesto dalla CI in .github/workflows/build-and-publish.yml,
# che cerca cv.pdf e cover_letter.pdf in root)
$out_dir = '.';
$pdf_dir = '.';
