from setuptools import setup, find_packages
import pathlib

# La ruta al directorio que contiene este archivo
HERE = pathlib.Path(__file__).parent

# El texto del archivo README
README = (HERE / "README.md").read_text(encoding="utf-8")

setup(
    name="sunat-exchange-rate",
    version="1.0.0",
    description="Cliente Python para obtener el tipo de cambio USD/PEN de SUNAT.",
    long_description=README,
    long_description_content_type="text/markdown",
    author="Vladimir Manchay",
    author_email="vladimanchgar32@gmail.com",
    license="MIT",
    classifiers=[
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Operating System :: OS Independent",
    ],
    packages=find_packages(exclude=("tests",)),
    include_package_data=True,
    install_requires=["requests", "openpyxl", "tkcalendar"],
    entry_points={
        "console_scripts": [
            "sunat-tc=sunat_exchange_rate.cli:run_cli",
        ],
        "gui_scripts": [
            "sunat-tc-gui=sunat_exchange_rate.gui:main",
        ]
    },
)