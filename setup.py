from setuptools import setup, find_packages

setup(
    name="lemma-impressions-ai",
    version="1.0.0",
    description="AI-powered Lemma SDK ad log analyzer with ML insights",
    author="Revati",
    python_requires=">=3.10",
    packages=find_packages(),
    include_package_data=True,
    package_data={
        "lemma_ai": ["templates/*.html", "static/*.css", "static/*.js"],
    },
    install_requires=[
        "flask>=3.0,<4.0",
        "gunicorn>=21.2,<23.0",
        "python-dotenv>=1.0,<2.0",
    ],
    entry_points={
        "console_scripts": [
            "lemma-ai=run:main",
        ],
    },
)
