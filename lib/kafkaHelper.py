# -*- coding: utf-8 -*-
"""
Kafka helper for data quality testing.
Supports producing test messages and consuming/verifying data from topics.
"""
import json
import time
from kafka import KafkaProducer, KafkaConsumer
from config import config


class KafkaHelper:
    """Kafka operations for test data injection and verification."""

    def __init__(self, bootstrap_servers=None, group_id=None):
        self.bootstrap_servers = bootstrap_servers or config.kafka_bootstrap_servers
        self.group_id = group_id or config.kafka_group_id

    def get_producer(self):
        return KafkaProducer(
            bootstrap_servers=self.bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode("utf-8"),
            key_serializer=lambda k: k.encode("utf-8") if k else None
        )

    def get_consumer(self, topic, auto_offset_reset="earliest",
                     enable_auto_commit=False, max_records=None):
        consumer = KafkaConsumer(
            topic,
            bootstrap_servers=self.bootstrap_servers,
            group_id=self.group_id,
            auto_offset_reset=auto_offset_reset,
            enable_auto_commit=enable_auto_commit,
            value_deserializer=lambda m: json.loads(m.decode("utf-8")),
            consumer_timeout_ms=10000
        )
        return consumer

    def send_message(self, topic, value, key=None):
        """Send a single message to a topic."""
        producer = self.get_producer()
        future = producer.send(topic, value=value, key=key)
        producer.flush()
        return future.get()

    def send_messages(self, topic, messages):
        """Send multiple messages to a topic."""
        producer = self.get_producer()
        for msg in messages:
            key = msg.get("key")
            value = msg.get("value")
            producer.send(topic, value=value, key=key)
        producer.flush()

    def consume_messages(self, topic, max_messages=100, timeout_seconds=30):
        """Consume messages from a topic for verification."""
        consumer = self.get_consumer(topic)
        messages = []
        end_time = time.time() + timeout_seconds
        for msg in consumer:
            messages.append({
                "key": msg.key,
                "value": msg.value,
                "partition": msg.partition,
                "offset": msg.offset,
                "timestamp": msg.timestamp
            })
            if len(messages) >= max_messages or time.time() > end_time:
                break
        consumer.close()
        return messages

    def count_messages(self, topic, timeout_seconds=30):
        """Count messages available in a topic."""
        return len(self.consume_messages(topic, timeout_seconds=timeout_seconds))

    def verify_message_count(self, topic, expected_count, tolerance=0,
                             timeout_seconds=30):
        """Verify message count matches expectation."""
        actual = self.count_messages(topic, timeout_seconds)
        diff = abs(actual - expected_count)
        return {
            "actual": actual,
            "expected": expected_count,
            "match": diff <= tolerance,
            "diff": diff
        }
