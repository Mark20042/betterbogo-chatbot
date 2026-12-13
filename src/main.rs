mod ask;
mod config;
mod db;
mod http;

use anyhow::Context;
use clap::{Parser, Subcommand};

#[derive(Parser)]
#[command(name = "betterbogo-chatbot")]
struct Cli {
    #[command(subcommand)]
    command: Command,
}

#[derive(Subcommand)]
enum Command {
    /// Listen on 0.0.0.0:$PORT and serve GET /health.
    Serve,
    /// Apply migrations/0001_init.sql.
    Migrate,
    /// City PDF ingest. Not in this session.
    Ingest,
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    init_tracing();
    let cli = Cli::parse();
    match cli.command {
        Command::Serve => http::serve().await,
        Command::Migrate => db::migrate().await,
        Command::Ingest => {
            anyhow::bail!("ingest starts in the next session, after /health passes")
        }
    }
}

fn init_tracing() {
    let filter = tracing_subscriber::EnvFilter::try_from_default_env()
        .unwrap_or_else(|_| tracing_subscriber::EnvFilter::new("info"));
    tracing_subscriber::fmt()
        .with_env_filter(filter)
        .json()
        .init();
}

pub fn require_database_url() -> anyhow::Result<String> {
    std::env::var("DATABASE_URL").context("DATABASE_URL is required")
}
