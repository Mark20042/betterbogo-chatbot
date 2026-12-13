use serde::Deserialize;

/// The Contact-page card. Phase 4 serves it before retrieval. This session only loads it.
#[derive(Debug, Deserialize)]
pub struct Hotlines {
    #[allow(dead_code)]
    pub source_url: String,
    #[allow(dead_code)]
    pub guide_url: String,
    pub lines: Vec<Hotline>,
}

#[derive(Debug, Deserialize)]
pub struct Hotline {
    #[allow(dead_code)]
    pub id: String,
    #[allow(dead_code)]
    pub title: String,
    #[allow(dead_code)]
    pub numbers: Vec<String>,
    #[allow(dead_code)]
    pub note: String,
}

pub fn load(path: &str) -> anyhow::Result<Hotlines> {
    let raw = std::fs::read_to_string(path)?;
    let hotlines: Hotlines = toml::from_str(&raw)?;
    if hotlines.lines.is_empty() {
        anyhow::bail!("{path} has no hotline lines");
    }
    Ok(hotlines)
}
