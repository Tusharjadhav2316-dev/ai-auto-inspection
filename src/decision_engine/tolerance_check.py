"""
Tolerance Check Module
Verify if measurements are within specified tolerances
"""

from typing import Dict, List, Tuple
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class ToleranceResult:
    """Result of tolerance check"""
    dimension_id: int
    expected_value: float
    measured_value: float
    tolerance_upper: float
    tolerance_lower: float
    passed: bool
    deviation: float
    deviation_percentage: float
    
    def __str__(self):
        status = "PASS" if self.passed else "FAIL"
        return (f"[{status}] Dimension {self.dimension_id}: "
                f"Expected {self.expected_value} ±{self.tolerance_upper}/-{self.tolerance_lower}, "
                f"Measured {self.measured_value}, "
                f"Deviation {self.deviation:.3f} ({self.deviation_percentage:.1f}%)")


def check_tolerance(expected: float, 
                   measured: float,
                   tolerance_upper: float,
                   tolerance_lower: float,
                   dimension_id: int = 0) -> ToleranceResult:
    """
    Check if measured value is within tolerance
    
    Args:
        expected: Expected dimension value
        measured: Measured dimension value
        tolerance_upper: Upper tolerance limit
        tolerance_lower: Lower tolerance limit
        dimension_id: Dimension identifier
        
    Returns:
        ToleranceResult object
    """
    # Calculate limits
    upper_limit = expected + tolerance_upper
    lower_limit = expected - tolerance_lower
    
    # Check if within tolerance
    passed = lower_limit <= measured <= upper_limit
    
    # Calculate deviation
    deviation = measured - expected
    deviation_percentage = (deviation / expected) * 100 if expected != 0 else 0
    
    result = ToleranceResult(
        dimension_id=dimension_id,
        expected_value=expected,
        measured_value=measured,
        tolerance_upper=tolerance_upper,
        tolerance_lower=tolerance_lower,
        passed=passed,
        deviation=deviation,
        deviation_percentage=deviation_percentage
    )
    
    logger.info(str(result))
    return result


def check_multiple_tolerances(dimensions: List[Dict], 
                             measurements: List[float]) -> List[ToleranceResult]:
    """
    Check multiple dimensions against tolerances
    
    Args:
        dimensions: List of dimension specifications
        measurements: List of measured values
        
    Returns:
        List of ToleranceResult objects
    """
    if len(dimensions) != len(measurements):
        logger.error("Mismatch between dimensions and measurements count")
        return []
    
    results = []
    
    for i, (dim, meas) in enumerate(zip(dimensions, measurements)):
        result = check_tolerance(
            expected=dim.get('value', 0),
            measured=meas,
            tolerance_upper=dim.get('tolerance_upper', 0),
            tolerance_lower=dim.get('tolerance_lower', 0),
            dimension_id=i
        )
        results.append(result)
    
    return results


def generate_tolerance_report(results: List[ToleranceResult]) -> Dict:
    """
    Generate comprehensive tolerance report
    
    Args:
        results: List of ToleranceResult objects
        
    Returns:
        Report dictionary
    """
    total = len(results)
    passed = sum(1 for r in results if r.passed)
    failed = total - passed
    
    # Calculate statistics
    deviations = [abs(r.deviation) for r in results]
    max_deviation = max(deviations) if deviations else 0
    avg_deviation = sum(deviations) / len(deviations) if deviations else 0
    
    report = {
        'total_dimensions': total,
        'passed': passed,
        'failed': failed,
        'pass_rate': (passed / total * 100) if total > 0 else 0,
        'max_deviation': max_deviation,
        'avg_deviation': avg_deviation,
        'results': results,
        'overall_pass': failed == 0
    }
    
    return report


def format_tolerance_report(report: Dict) -> str:
    """
    Format tolerance report as string
    
    Args:
        report: Report dictionary
        
    Returns:
        Formatted report string
    """
    lines = []
    lines.append("=" * 70)
    lines.append("TOLERANCE CHECK REPORT")
    lines.append("=" * 70)
    lines.append(f"Total Dimensions: {report['total_dimensions']}")
    lines.append(f"Passed: {report['passed']}")
    lines.append(f"Failed: {report['failed']}")
    lines.append(f"Pass Rate: {report['pass_rate']:.1f}%")
    lines.append(f"Max Deviation: {report['max_deviation']:.3f}")
    lines.append(f"Avg Deviation: {report['avg_deviation']:.3f}")
    lines.append(f"Overall: {'PASS' if report['overall_pass'] else 'FAIL'}")
    lines.append("=" * 70)
    lines.append("\nDetailed Results:")
    lines.append("-" * 70)
    
    for result in report['results']:
        lines.append(str(result))
    
    lines.append("=" * 70)
    
    return "\n".join(lines)


def calculate_cpk(measurements: List[float],
                 expected: float,
                 tolerance_upper: float,
                 tolerance_lower: float) -> float:
    """
    Calculate Cpk (Process Capability Index)
    
    Args:
        measurements: List of measured values
        expected: Expected value
        tolerance_upper: Upper tolerance
        tolerance_lower: Lower tolerance
        
    Returns:
        Cpk value
    """
    import numpy as np
    
    if not measurements:
        return 0.0
    
    # Calculate mean and standard deviation
    mean = np.mean(measurements)
    std = np.std(measurements, ddof=1)
    
    if std == 0:
        return float('inf')
    
    # Calculate Cpk
    upper_limit = expected + tolerance_upper
    lower_limit = expected - tolerance_lower
    
    cpu = (upper_limit - mean) / (3 * std)
    cpl = (mean - lower_limit) / (3 * std)
    
    cpk = min(cpu, cpl)
    
    return cpk


def identify_outliers(measurements: List[float],
                     expected: float,
                     tolerance_upper: float,
                     tolerance_lower: float) -> List[Tuple[int, float]]:
    """
    Identify outlier measurements
    
    Args:
        measurements: List of measured values
        expected: Expected value
        tolerance_upper: Upper tolerance
        tolerance_lower: Lower tolerance
        
    Returns:
        List of (index, value) tuples for outliers
    """
    upper_limit = expected + tolerance_upper
    lower_limit = expected - tolerance_lower
    
    outliers = []
    for i, meas in enumerate(measurements):
        if meas < lower_limit or meas > upper_limit:
            outliers.append((i, meas))
    
    return outliers


if __name__ == "__main__":
    # Test tolerance checking
    print("Tolerance Check Module Test")
    
    # Test single tolerance check
    result = check_tolerance(
        expected=6.3,
        measured=6.28,
        tolerance_upper=0.1,
        tolerance_lower=0.1,
        dimension_id=1
    )
    print(f"\n{result}")
    
    # Test multiple dimensions
    dimensions = [
        {'value': 6.3, 'tolerance_upper': 0.1, 'tolerance_lower': 0.1},
        {'value': 12.5, 'tolerance_upper': 0.2, 'tolerance_lower': 0.1},
        {'value': 4.2, 'tolerance_upper': 0.05, 'tolerance_lower': 0.05}
    ]
    
    measurements = [6.28, 12.52, 4.25]
    
    results = check_multiple_tolerances(dimensions, measurements)
    
    # Generate report
    report = generate_tolerance_report(results)
    print(f"\n{format_tolerance_report(report)}")
    
    print("\n✓ Tolerance check module ready")