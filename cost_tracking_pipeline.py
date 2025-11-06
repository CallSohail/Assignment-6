"""
title: Cost Tracking Pipeline
author: Your Name
date: 2025-11-06
version: 1.0
license: MIT
description: Track token usage and estimated costs per user and model
requirements: None
"""

from typing import List, Optional
from pydantic import BaseModel
import json
import time
from datetime import datetime


class Pipeline:
    class Valves(BaseModel):
        """Configuration parameters"""
        pipelines: List[str] = []
        priority: int = 0

        # Cost per 1M tokens (adjust based on your provider)
        gpt4_input_cost: float = 30.0  # $30 per 1M input tokens
        gpt4_output_cost: float = 60.0  # $60 per 1M output tokens
        gpt35_input_cost: float = 0.5  # $0.50 per 1M input tokens
        gpt35_output_cost: float = 1.5  # $1.50 per 1M output tokens
        claude_input_cost: float = 15.0  # $15 per 1M input tokens
        claude_output_cost: float = 75.0  # $75 per 1M output tokens

        # Enable/disable features
        log_to_file: bool = True
        log_file_path: str = "/app/pipelines/cost_tracking.jsonl"

    def __init__(self):
        self.type = "filter"
        self.name = "Cost Tracking Pipeline"
        self.valves = self.Valves()

        # In-memory storage (in production, use a database)
        self.usage_stats = {}

    async def on_startup(self):
        print(f"on_startup:{__name__}")
        print("Cost Tracking Pipeline initialized")

    async def on_shutdown(self):
        print(f"on_shutdown:{__name__}")
        # Save final stats
        if self.valves.log_to_file:
            self._save_stats()

    async def inlet(self, body: dict, user: dict) -> dict:
        """Track incoming request"""
        print(f"inlet:{__name__}")

        # Store request timestamp and details
        body["_cost_tracking"] = {
            "user_id": user.get("id", "unknown"),
            "user_email": user.get("email", "unknown"),
            "timestamp": time.time(),
            "model": body.get("model", "unknown"),
            "request_tokens": self._count_tokens(body.get("messages", []))
        }

        return body

    async def outlet(self, body: dict, user: dict) -> dict:
        """Calculate costs and log usage"""
        print(f"outlet:{__name__}")

        # Get tracking data from inlet
        tracking_data = body.get("_cost_tracking", {})
        if not tracking_data:
            return body

        # Calculate token usage
        messages = body.get("messages", [])
        response_tokens = 0

        # Get the last assistant message (the response)
        for msg in reversed(messages):
            if msg.get("role") == "assistant":
                response_tokens = self._count_tokens([msg])
                break

        request_tokens = tracking_data.get("request_tokens", 0)
        total_tokens = request_tokens + response_tokens
        model = tracking_data.get("model", "unknown")

        # Calculate cost
        cost = self._calculate_cost(model, request_tokens, response_tokens)

        # Create usage record
        usage_record = {
            "timestamp": datetime.fromtimestamp(tracking_data["timestamp"]).isoformat(),
            "user_id": tracking_data["user_id"],
            "user_email": tracking_data["user_email"],
            "model": model,
            "request_tokens": request_tokens,
            "response_tokens": response_tokens,
            "total_tokens": total_tokens,
            "estimated_cost_usd": round(cost, 6),
            "duration_seconds": round(time.time() - tracking_data["timestamp"], 2)
        }

        # Update in-memory stats
        user_id = tracking_data["user_id"]
        if user_id not in self.usage_stats:
            self.usage_stats[user_id] = {
                "total_requests": 0,
                "total_tokens": 0,
                "total_cost": 0.0,
                "by_model": {}
            }

        self.usage_stats[user_id]["total_requests"] += 1
        self.usage_stats[user_id]["total_tokens"] += total_tokens
        self.usage_stats[user_id]["total_cost"] += cost

        if model not in self.usage_stats[user_id]["by_model"]:
            self.usage_stats[user_id]["by_model"][model] = {
                "requests": 0,
                "tokens": 0,
                "cost": 0.0
            }

        self.usage_stats[user_id]["by_model"][model]["requests"] += 1
        self.usage_stats[user_id]["by_model"][model]["tokens"] += total_tokens
        self.usage_stats[user_id]["by_model"][model]["cost"] += cost

        # Log to file
        if self.valves.log_to_file:
            self._log_usage(usage_record)

        # Print summary
        print(f"Usage: {total_tokens} tokens, ${cost:.6f} for user {user_id}")

        # Clean up tracking data before sending to user
        if "_cost_tracking" in body:
            del body["_cost_tracking"]

        return body

    def _count_tokens(self, messages: List[dict]) -> int:
        """
        Rough token estimation (4 chars ≈ 1 token)
        For production, use tiktoken library for accurate counting
        """
        total_chars = 0
        for msg in messages:
            content = msg.get("content", "")
            if isinstance(content, str):
                total_chars += len(content)
            elif isinstance(content, list):
                for item in content:
                    if isinstance(item, dict) and "text" in item:
                        total_chars += len(item["text"])

        # Rough estimation: 4 characters per token
        return total_chars // 4

    def _calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """Calculate estimated cost based on model and token usage"""
        model_lower = model.lower()

        # Determine cost rates based on model
        if "gpt-4" in model_lower:
            input_cost = self.valves.gpt4_input_cost
            output_cost = self.valves.gpt4_output_cost
        elif "gpt-3.5" in model_lower or "gpt-35" in model_lower:
            input_cost = self.valves.gpt35_input_cost
            output_cost = self.valves.gpt35_output_cost
        elif "claude" in model_lower:
            input_cost = self.valves.claude_input_cost
            output_cost = self.valves.claude_output_cost
        else:
            # Default to GPT-3.5 pricing for unknown models
            input_cost = self.valves.gpt35_input_cost
            output_cost = self.valves.gpt35_output_cost

        # Calculate cost (rates are per 1M tokens)
        total_cost = (input_tokens * input_cost / 1_000_000) + \
                     (output_tokens * output_cost / 1_000_000)

        return total_cost

    def _log_usage(self, record: dict):
        """Log usage to JSONL file"""
        try:
            with open(self.valves.log_file_path, "a") as f:
                f.write(json.dumps(record) + "\n")
        except Exception as e:
            print(f"Error logging usage: {e}")

    def _save_stats(self):
        """Save aggregated stats"""
        try:
            stats_file = self.valves.log_file_path.replace(".jsonl", "_summary.json")
            with open(stats_file, "w") as f:
                json.dumps(self.usage_stats, f, indent=2)
            print(f"Saved usage stats to {stats_file}")
        except Exception as e:
            print(f"Error saving stats: {e}")

    def get_user_stats(self, user_id: str) -> dict:
        """Get stats for a specific user"""
        return self.usage_stats.get(user_id, {})

    def get_total_stats(self) -> dict:
        """Get total stats across all users"""
        total = {
            "total_users": len(self.usage_stats),
            "total_requests": 0,
            "total_tokens": 0,
            "total_cost": 0.0
        }

        for user_stats in self.usage_stats.values():
            total["total_requests"] += user_stats["total_requests"]
            total["total_tokens"] += user_stats["total_tokens"]
            total["total_cost"] += user_stats["total_cost"]

        return total
