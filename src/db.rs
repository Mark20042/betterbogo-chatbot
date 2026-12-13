use sqlx::postgres::PgPoolOptions;
use sqlx::PgPool;

pub async fn pool(database_url: &str) -> anyhow::Result<PgPool> {
    let pool = PgPoolOptions::new()
        .max_connections(5)
        .connect(database_url)
        .await?;
    Ok(pool)
}

pub async fn migrate() -> anyhow::Result<()> {
    let database_url = crate::require_database_url()?;
    let pool = pool(&database_url).await?;
    sqlx::migrate!("./migrations").run(&pool).await?;
    tracing::info!("migrations applied");
    Ok(())
}
