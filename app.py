"""Vercel WSGI entry point; application behavior lives in the Python package."""

from aeef.web import app

__all__ = ["app"]
