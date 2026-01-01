from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="backupforge",
    version="1.0.0",
    author="BackupForge Team",
    author_email="basnetrajesh245@gmail.com",
    description="A command-line database backup utility",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-repo/backupforge",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.7",
    install_requires=[
        "click>=8.0.0",
        "boto3>=1.26.0",
        "requests>=2.25.0",
        "schedule>=1.1.0",
    ],
    entry_points={
        "console_scripts": [
            "backupforge=backupforge:main",
        ],
    },
)
