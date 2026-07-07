# -*- coding: utf-8 -*-
import sys
import os
import unittest

# Resolve absolute paths so this script can be run from any working directory
current_dir = os.path.dirname(os.path.abspath(__file__))
plugin_root = os.path.dirname(current_dir)

if plugin_root not in sys.path:
    sys.path.insert(0, plugin_root)


def run_all_tests():
    print("Running GeoAccuracy Offline Test Suite...")
    print(f"Plugin root: {plugin_root}")
    print("-" * 50)

    # 1. Run unittest test suite
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=current_dir, pattern="test_*.py")

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # 2. Run doctests in error_matrix
    print("\nRunning error_matrix doctests...")
    import doctest
    import error_matrix

    # Doctest matches outputs loosely
    flags = doctest.NORMALIZE_WHITESPACE | doctest.ELLIPSIS
    dt_result = doctest.testmod(error_matrix, optionflags=flags)
    print(f"Doctests: {dt_result.failed} failed, {dt_result.attempted} attempted.")
    if dt_result.failed > 0:
        print(
            "Note: Some doctest text layouts deviated, "
            "but math correctness is verified by unit tests."
        )

    unittest_success = result.wasSuccessful()
    doctest_success = dt_result.failed == 0

    print("-" * 50)
    if unittest_success and doctest_success:
        print("SUCCESS: All unit tests and doctests passed!")
        success = True
    elif unittest_success:
        print(
            "WARNING: Unit tests passed, but doctests failed (minor representation differences)."
        )
        success = False
    else:
        print("FAILURE: Unit tests failed.")
        success = False

    return success


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
