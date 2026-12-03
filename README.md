# EAF2Txt
*v1.0 released 3 December 2026*

This script converts `.eaf` files from [ELAN](https://archive.mpi.nl/tla/elan) into text transcripts. It also identifies the language of each tier (if >95% confidence), if that matters to you.

## Disclaimer

I'm releasing this code in case someone finds it useful, but I wrote it for my own uses, so it may not necessarily work for yours. I've added some commentary in the code for ease-of use, but [please reach out to me for questions](sjsrlinguistica.github.io).

## Dependencies

The script requires [py3langid](https://pypi.org/project/py3langid/). It installs the package with `pip` if it is not already available.

## Usage

1. Place your `.eaf` files in the `input/` directory.
2. From the project directory, run:

   ```bash
   python parseEAF.py
   ```

3. Select the tiers, per file, that you would like in the transcript.
4. Find the generated transcripts in the `output/` directory.

## License
This project is licensed under the BSD 3-Clause License - see the [LICENSE](/LICENSE.txt) file for details.

## Citation

ELAN (Version 7.2) [Computer software]. (2026). Nijmegen: Max Planck Institute for Psycholinguistics, The Language Archive. Retrieved from [https://archive.mpi.nl/tla/elan](https://archive.mpi.nl/tla/elan).

