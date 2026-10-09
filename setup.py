"""Setup script for regos-django."""

from setuptools import find_packages, setup

setup(
    name="regos-django",
    version="1.0.0",
    description="Professional REGOS ERP & POS Integration Library for Django",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    author="Edison Integrations Team",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "django>=3.2",
        "httpx>=0.24.0",
        "pydantic>=2.0.0",
        "asgiref>=3.3.2",
    ],
    classifiers=[
        "Framework :: Django",
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
    ],
)
