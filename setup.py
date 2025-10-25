from setuptools import setup, Extension
from setuptools.command.build_ext import build_ext
import platform
import numpy


class build_ext_custom(build_ext):
    def build_extensions(self):
        # Add numpy include directory
        numpy_include = numpy.get_include()
        for ext in self.extensions:
            ext.include_dirs.append(numpy_include)
        
        # Set compiler flags based on platform
        if platform.system() == "Windows":
            libraries = []
        else:
            libraries = ['m']
            
        for ext in self.extensions:
            ext.libraries.extend(libraries)
            
        super().build_extensions()


def get_extensions():
    """Configure Cython extensions"""
    try:
        from Cython.Build import cythonize
        
        # Define the extension using .pyx source
        extensions = [
            Extension(
                "minepy.mine",
                sources=["minepy/mine.pyx", "libmine/mine.c"],
                include_dirs=[],  # Will be populated in build_extensions
                libraries=[],     # Will be populated in build_extensions
                extra_compile_args=['-Wall'] if platform.system() != "Windows" else []
            )
        ]
        
        # Cythonize the extensions
        return cythonize(
            extensions,
            compiler_directives={
                'language_level': 3,
                'embedsignature': True,
            }
        )
        
    except ImportError:
        # Fallback to pre-compiled C files if Cython is not available
        # This should not happen with pyproject.toml build requirements
        raise ImportError(
            "Cython is required to build this package. "
            "Please install Cython>=3.0.0"
        )


ext_modules = get_extensions()

# Setup configuration - metadata is now in pyproject.toml
setup(
    ext_modules=ext_modules,
    cmdclass={'build_ext': build_ext_custom}
)
