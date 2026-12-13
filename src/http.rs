use std::net::SocketAddr;

use axum::extract::State;
use axum::http::StatusCode;
use axum::routing::get;
use axum::{Json, Router};
use serde::Serialize;
use sqlx::PgPool;
use tower_http::trace::TraceLayer;

use crate::config::Config;

pub async fn serve() -> anyhow::Result<()> {
    let config = Config::from_env()?;
    let pool = crate::db::pool(&config.database_url).await?;
    let hotlines = crate::ask::load("data/hotlines.toml")?;
    tracing::info!(
        count = hotlines.lines.len(),
        "hotline card loaded; the ask route is not served yet"
    );

    let app = Router::new()
        .route("/health", get(health))
        .layer(TraceLayer::new_for_http())
        .with_state(pool);

    let addr = SocketAddr::from(([0, 0, 0, 0], config.port));
    let listener = tokio::net::TcpListener::bind(addr).await?;
    tracing::info!(%addr, "listening");
    axum::serve(listener, app).await?;
    Ok(())
}

#[derive(Serialize)]
struct HealthBody {
    status: &'static str,
}

async fn health(State(pool): State<PgPool>) -> (StatusCode, Json<HealthBody>) {
    match sqlx::query("SELECT 1").execute(&pool).await {
        Ok(_) => (StatusCode::OK, Json(HealthBody { status: "ok" })),
        Err(err) => {
            tracing::error!(error = %err, "postgres health check failed");
            (
                StatusCode::SERVICE_UNAVAILABLE,
                Json(HealthBody {
                    status: "unavailable",
                }),
            )
        }
    }
}
