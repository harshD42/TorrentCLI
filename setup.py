from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="torrent-cli",
    version="1.0.0",
    author="Torrent CLI Team",
    description="A professional CLI tool for searching and downloading torrents",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "click>=8.1.7",
        "playwright>=1.40.0",
        "beautifulsoup4>=4.12.2",
        "lxml>=4.9.3",
        "pydantic>=2.5.0",
        "pydantic-settings>=2.1.0",
        "rich>=13.7.0",
        "requests>=2.31.0",
        "PyYAML>=6.0.1",
        "transmission-rpc>=7.0.3",
        "diskcache>=5.6.3",
    ],
    entry_points={
        "console_scripts": [
            "torrent-cli=torrent_cli.cli:cli",
        ],
    },
)