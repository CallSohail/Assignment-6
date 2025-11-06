"""
title: Advanced Function Calling Pipeline
author: Your Name
date: 2025-11-06
version: 1.0
license: MIT
description: A pipeline with custom tools/functions for the LLM to use
requirements: requests
"""

from typing import List, Union, Generator, Iterator, Callable
from pydantic import BaseModel
import os
import json
import requests
from datetime import datetime


class Pipeline:
    class Valves(BaseModel):
        """Configuration parameters"""
        pipelines: List[str] = []
        priority: int = 0
        api_key: str = ""

    def __init__(self):
        self.type = "filter"
        self.name = "Advanced Function Calling Pipeline"
        self.valves = self.Valves(
            **{"api_key": os.getenv("PIPELINE_API_KEY", "")}
        )
        self.tools = self.get_tools()

    def get_tools(self) -> List[dict]:
        """Define custom tools/functions for the LLM"""
        return [
            {
                "type": "function",
                "function": {
                    "name": "get_current_time",
                    "description": "Get the current time in a specific timezone",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "timezone": {
                                "type": "string",
                                "description": "The timezone (e.g., 'UTC', 'America/New_York')",
                                "default": "UTC"
                            }
                        },
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "web_search",
                    "description": "Search the web for information",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "The search query"
                            }
                        },
                        "required": ["query"]
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "calculate",
                    "description": "Perform mathematical calculations",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "expression": {
                                "type": "string",
                                "description": "The mathematical expression to evaluate"
                            }
                        },
                        "required": ["expression"]
                    },
                },
            }
        ]

    async def on_startup(self):
        print(f"on_startup:{__name__}")

    async def on_shutdown(self):
        print(f"on_shutdown:{__name__}")

    async def inlet(self, body: dict, user: dict) -> dict:
        """Add tools to the request"""
        print(f"inlet:{__name__}")

        # Add tools to the request
        if "tools" not in body:
            body["tools"] = self.tools
        else:
            body["tools"].extend(self.tools)

        return body

    async def outlet(self, body: dict, user: dict) -> dict:
        """Handle tool calls and return results"""
        print(f"outlet:{__name__}")

        messages = body.get("messages", [])
        if not messages:
            return body

        last_message = messages[-1]

        # Check if the LLM wants to call a function
        if last_message.get("role") == "assistant" and "tool_calls" in last_message:
            tool_calls = last_message["tool_calls"]

            for tool_call in tool_calls:
                function_name = tool_call["function"]["name"]
                function_args = json.loads(tool_call["function"]["arguments"])

                # Execute the function
                result = self.execute_function(function_name, function_args)

                # Add the function result to messages
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "name": function_name,
                    "content": json.dumps(result)
                })

        return body

    def execute_function(self, function_name: str, args: dict) -> dict:
        """Execute the called function"""

        if function_name == "get_current_time":
            timezone = args.get("timezone", "UTC")
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            return {
                "time": current_time,
                "timezone": timezone
            }

        elif function_name == "web_search":
            query = args.get("query", "")
            # Placeholder - integrate with actual search API
            return {
                "query": query,
                "results": "This would contain actual search results"
            }

        elif function_name == "calculate":
            expression = args.get("expression", "")
            try:
                # WARNING: eval is dangerous in production!
                # Use a safer math parser library instead
                result = eval(expression)
                return {
                    "expression": expression,
                    "result": result
                }
            except Exception as e:
                return {
                    "expression": expression,
                    "error": str(e)
                }

        return {"error": f"Unknown function: {function_name}"}
