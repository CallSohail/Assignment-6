"""
title: Simple Custom Response Pipeline
author: Your Name
date: 2025-11-06
version: 1.0
license: MIT
description: A simple pipeline that adds a custom prefix to all responses
requirements: None
"""

from typing import List, Union, Generator, Iterator
from pydantic import BaseModel


class Pipeline:
    class Valves(BaseModel):
        """Configuration parameters that can be changed from the UI"""
        pipelines: List[str] = []
        priority: int = 0
        custom_prefix: str = "AI Assistant: "
        enabled: bool = True

    def __init__(self):
        self.type = "filter"  # or "pipe"
        self.name = "Simple Custom Response Filter"
        self.valves = self.Valves()
        pass

    async def on_startup(self):
        """Called when the server starts"""
        print(f"on_startup:{__name__}")
        pass

    async def on_shutdown(self):
        """Called when the server shuts down"""
        print(f"on_shutdown:{__name__}")
        pass

    async def inlet(self, body: dict, user: dict) -> dict:
        """
        Modify incoming messages before they reach the model
        This is called BEFORE the request goes to the LLM
        """
        print(f"inlet:{__name__}")
        print(f"User: {user}")
        print(f"Inlet body: {body}")

        if not self.valves.enabled:
            return body

        # Example: Add a system message to guide the model
        messages = body.get("messages", [])
        if messages and messages[0].get("role") != "system":
            messages.insert(0, {
                "role": "system",
                "content": "You are a helpful AI assistant. Be concise and friendly."
            })
            body["messages"] = messages

        return body

    async def outlet(self, body: dict, user: dict) -> dict:
        """
        Modify outgoing messages before they reach the user
        This is called AFTER the LLM generates a response
        """
        print(f"outlet:{__name__}")
        print(f"Outlet body: {body}")

        if not self.valves.enabled:
            return body

        # Example: Add a prefix to the response
        messages = body.get("messages", [])
        if messages:
            last_message = messages[-1]
            if last_message.get("role") == "assistant":
                content = last_message.get("content", "")
                last_message["content"] = f"{self.valves.custom_prefix}{content}"

        return body
