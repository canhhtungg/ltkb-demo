"""Database router tách riêng cơ sở dữ liệu tài khoản (accounts.sqlite3)."""


class AccountsDatabaseRouter:
    """Định tuyến toàn bộ model thuộc app `accounts` sang database `accounts`."""

    route_app_labels = {"accounts"}
    db_alias = "accounts"

    def db_for_read(self, model, **hints):
        if model._meta.app_label in self.route_app_labels:
            return self.db_alias
        return None

    def db_for_write(self, model, **hints):
        if model._meta.app_label in self.route_app_labels:
            return self.db_alias
        return None

    def allow_relation(self, obj1, obj2, **hints):
        in_accounts_1 = obj1._meta.app_label in self.route_app_labels
        in_accounts_2 = obj2._meta.app_label in self.route_app_labels
        if in_accounts_1 or in_accounts_2:
            return in_accounts_1 and in_accounts_2
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        if app_label in self.route_app_labels:
            return db == self.db_alias
        if db == self.db_alias:
            return False
        return None
