VERSION = "v6.0.0"

from .app import Application

def main():
    return Application().exec()