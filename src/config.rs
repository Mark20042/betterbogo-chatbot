use anyhow::Context;

pub struct Config {
    pub database_url: String,
    pub port: u16,
}

impl Config {
    pub fn from_env() -> anyhow::Result<Self> {
        let database_url = crate::require_database_url()?;
        let port = std::env::var("PORT")
            .ok()
            .map(|value| {
                value
                    .parse::<u16>()
                    .with_context(|| format!("PORT must be a number, got {value}"))
            })
            .transpose()?
            .unwrap_or(8080);
        Ok(Self { database_url, port })
    }
}
