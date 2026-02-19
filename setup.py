from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="educational-dataset-generator",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Generate realistic educational datasets with students, courses, CLOs, quizzes, and engagement data",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/educational-dataset-generator",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 4 - Beta",
        "Intended Audience :: Education",
        "Intended Audience :: Developers",
        "Topic :: Education",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.7",
    install_requires=[
        "faker>=8.0.0",
        "pandas>=1.3.0",
    ],
    entry_points={
        "console_scripts": [
            "generate-dataset=generate_and_convert:main",
        ],
    },
)
