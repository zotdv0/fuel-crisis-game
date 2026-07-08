from abc import ABC, abstractmethod
from typing import Literal

from src.settings import Settings, get_settings


class DBProfile(ABC):
    _settings: Settings

    def __init__(self) -> None:
        self._settings = get_settings()

    @abstractmethod
    def host(self) -> str: ...

    @abstractmethod
    def port(self) -> int: ...

    @abstractmethod
    def user(self) -> str: ...

    @abstractmethod
    def password(self) -> str: ...

    @abstractmethod
    def database(self) -> str: ...

    def get_url(self) -> str:
        host = self.host()
        port = self.port()
        user = self.user()
        password = self.password()
        database = self.database()
        hostport = f"{host}:{port}" if port else host
        userpass = f"{user}:{password}" if password else user
        domain = f"{userpass}@{hostport}" if userpass else hostport
        return f"{domain}/{database}"


class LocalDBProfile(DBProfile, ABC):
    def host(self) -> str:
        return self._settings.local_db_host

    def port(self) -> int:
        return self._settings.local_db_port


class RemoteDBProfile(DBProfile, ABC):
    def host(self) -> str:
        return self._settings.prod_db_host

    def port(self) -> int:
        return self._settings.prod_db_port


class DevDBProfile(LocalDBProfile):
    def user(self) -> str:
        return self._settings.dev_db_user

    def password(self) -> str:
        return self._settings.dev_db_password

    def database(self) -> str:
        return self._settings.dev_db_name


class TestDBProfile(LocalDBProfile):
    def user(self) -> str:
        return self._settings.test_db_user

    def password(self) -> str:
        return self._settings.test_db_password

    def database(self) -> str:
        return self._settings.test_db_name


class AppDBProfile(RemoteDBProfile):
    def user(self) -> str:
        return self._settings.prod_app_user

    def password(self) -> str:
        return self._settings.prod_app_password

    def database(self) -> str:
        return self._settings.prod_db_name


class AdminDBProfile(RemoteDBProfile):
    def user(self) -> str:
        return self._settings.prod_admin_user

    def password(self) -> str:
        return self._settings.prod_admin_password

    def database(self) -> str:
        return self._settings.prod_db_name


def get_db_target(
    target: Literal["dev", "test", "prod"] = "dev",
    admin: bool = False,
    async_: bool = False,
) -> str:
    engine = "postgresql"
    driver = "asyncpg" if async_ else "psycopg"
    if target == "prod":
        profile = AdminDBProfile if admin else AppDBProfile
    elif target == "test":
        profile = TestDBProfile
    else:
        profile = DevDBProfile
    url = profile().get_url()
    return f"{engine}+{driver}://{url}"
