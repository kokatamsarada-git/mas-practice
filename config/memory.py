"""
Memory configuration file. This file is used to configure the memory settings for the application.
"""

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore


#short term memory configuration

checkppointer = InMemorySaver()

#long term memory configuration
store = InMemoryStore()