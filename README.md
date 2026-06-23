# Pyroxene Prism Explorer v1.0

Pyroxene Prism Explorer is a computational software developed for equilibrium field analysis and three-dimensional prism-space visualization of quadrilateral pyroxenes. The software is designed to assist in the interpretation of pyroxene compositions through geometric, thermodynamic, and equilibrium-based approaches.

It provides an interactive graphical interface for loading pyroxene compositional datasets, selecting equilibrium databases, applying pressure-temperature constraints, and visualizing mineral compositions within the Enstatite-Ferrosilite-Diopside-Hedenbergite prism.

## Features

- Interactive graphical user interface (GUI)
- Import measured pyroxene datasets (.xlsx / .csv)
- Import equilibrium thermodynamic database (.xlsx / .csv)
- Pressure selection (1, 2, 5, and 10 kbar)
- Temperature range filtering
- Equilibrium field identification
- Volume membership analysis
- Surface distance calculations
- Interactive 3D prism visualization
- Export results to Excel

## Scientific Scope

The software is intended for:

- Pyroxene quadrilateral analysis
- Meteorite petrology
- Igneous petrology
- Experimental petrology
- Equilibrium thermobarometry
- Planetary material studies
- Ureilite pyroxene investigations

## Input Requirements

### 1\. Measured Dataset

Accepted formats:

- .xlsx
- .csv

Required columns:

| Column Name   | Description             |
| ------------- | ----------------------- |
| Sample        | Sample identifier       |
| En            | Enstatite component     |
| Fs            | Ferrosilite component   |
| Di            | Diopside component      |
| Hd            | Hedenbergite component  |
| Pyroxene_type | Pyroxene classification |

### 2\. Equilibrium Database

Accepted formats:

- .xlsx
- .csv

Required thermodynamic fields:

- Pressure (kbar)
- Temperature (°C)
- En
- Fs
- Di
- Hd

## Installation

Clone repository:

git clone <https://github.com/yourusername/Pyroxene-Prism-Explorer.git>  
cd Pyroxene-Prism-Explorer

Install dependencies:

pip install -r requirements.txt

## Running from Source

python gui.py

## Running Executable

Go to:

dist/Pyroxene Prism Explorer v1.0 Final.exe

Double-click to launch.

## Outputs

The software exports:

- Equilibrium field results (.xlsx)
- Volume membership results (.xlsx)
- Surface distance results (.xlsx)

It also generates:

- Interactive 3D prism visualization

## Methodological Notes

The current version implements:

- Prism-space compositional mapping
- Pressure-filtered equilibrium datasets
- Temperature-constrained field analysis
- Bounding-box volume approximation

Future versions will include:

- Full surface registry implementation
- Polyhedral inclusion testing
- Inverse thermobarometric calculations
- Advanced equilibrium surface modelling

## Version History

### v1.0

Initial public release

Includes:

- GUI implementation
- Data import
- Pressure filtering
- Temperature filtering
- Equilibrium field analysis
- Volume membership engine
- Surface distance engine
- Export system
- Executable packaging

## Citation

If you use this software in research, please cite:

Jadhav, S. (2026). _Pyroxene Prism Explorer v1.0: A computational tool for phase equilibrium field analysis in 3D pyroxene quadrilateral._

## License

This project is licensed under the MIT License.

## Author

Siddhesh Jadhav

Research areas:

- Pyroxene thermodynamics
- Meteorite petrology
- Planetary materials
- Computational mineralogy