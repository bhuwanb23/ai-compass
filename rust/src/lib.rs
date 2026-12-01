use pyo3::prelude::*;

/// Placeholder for Phase 2 buzzword-density scoring.
#[pyfunction]
fn score_buzzword_density(description: &str) -> f64 {
    let _ = description;
    0.0
}

/// Placeholder for Phase 2 subscription-pricing pattern detection.
#[pyfunction]
fn detect_pricing_dark_patterns(pricing_text: &str) -> Vec<String> {
    let _ = pricing_text;
    Vec::new()
}

/// Placeholder for Phase 2 category-aware permission checks.
#[pyfunction]
fn score_permission_anomaly(
    app_category: &str,
    permissions: Vec<String>,
) -> (f64, Vec<String>) {
    let _ = (app_category, permissions);
    (0.0, Vec::new())
}

#[pymodule]
fn compass_core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(score_buzzword_density, m)?)?;
    m.add_function(wrap_pyfunction!(detect_pricing_dark_patterns, m)?)?;
    m.add_function(wrap_pyfunction!(score_permission_anomaly, m)?)?;
    Ok(())
}
