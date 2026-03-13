import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

    # MySQL (PyMySQL) connection string example:
    # mysql+pymysql://user:password@localhost:3306/examenPizzas?charset=utf8mb4
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "mysql+pymysql://root:,vL&W}Z9dBXLJYjGGpux]itZ;-GNea_wgC{G}4Z6,gHX}.*hWh@localhost:3306/examenPizzas?charset=utf8mb4",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

