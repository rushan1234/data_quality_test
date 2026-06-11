# -*- coding: utf-8 -*-
"""
Configuration parser for data quality test framework.
Reads conf.cfg and provides config values as module-level attributes.
"""
import os
import configparser

CONF_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "conf.cfg")


class Config:
    """Parse conf.cfg and expose values as attributes."""

    def __init__(self, conf_path=None):
        self._cfp = configparser.ConfigParser()
        self._cfp.read(conf_path or CONF_FILE)

    # ---- MySQL ----
    @property
    def mysql_host(self):
        return self._cfp.get("mysql", "host", fallback="127.0.0.1")

    @property
    def mysql_port(self):
        return self._cfp.getint("mysql", "port", fallback=3306)

    @property
    def mysql_user(self):
        return self._cfp.get("mysql", "user", fallback="root")

    @property
    def mysql_password(self):
        return self._cfp.get("mysql", "password", fallback="")

    @property
    def mysql_charset(self):
        return self._cfp.get("mysql", "charset", fallback="utf8mb4")

    # ---- Hive ----
    @property
    def hive_host(self):
        return self._cfp.get("hive", "host", fallback="127.0.0.1")

    @property
    def hive_port(self):
        return self._cfp.getint("hive", "port", fallback=10000)

    @property
    def hive_database(self):
        return self._cfp.get("hive", "database", fallback="default")

    # ---- Spark ----
    @property
    def spark_master(self):
        return self._cfp.get("spark", "master", fallback="local[*]")

    @property
    def spark_app_name(self):
        return self._cfp.get("spark", "app_name", fallback="data_quality_test")

    # ---- Kafka ----
    @property
    def kafka_bootstrap_servers(self):
        return self._cfp.get("kafka", "bootstrap_servers", fallback="127.0.0.1:9092")

    @property
    def kafka_group_id(self):
        return self._cfp.get("kafka", "group_id", fallback="data_quality_test_group")

    # ---- Redis ----
    @property
    def redis_ip(self):
        return self._cfp.get("redis", "redis_ip", fallback="127.0.0.1")

    @property
    def redis_port(self):
        return self._cfp.getint("redis", "redis_port", fallback=6379)

    # ---- Report ----
    @property
    def report_path(self):
        return self._cfp.get("report", "report_path", fallback="./report")

    @property
    def report_api(self):
        return self._cfp.get("report", "report_api", fallback="")

    # ---- SLA ----
    @property
    def max_delay_hours(self):
        return self._cfp.getint("sla", "max_delay_hours", fallback=4)


# Module-level singleton for convenience: from config import config
config = Config()
