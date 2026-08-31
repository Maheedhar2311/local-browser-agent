import os
import sys

# Add project root to Python path
PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import streamlit as st
import asyncio

from agent import BrowserAgent




logs = st.empty()

history = []


def ui_logger(message):

    history.append(str(message))

    logs.code("\n".join(history))


instruction = st.text_input("Instruction")

if st.button("Run Agent"):

    agent = BrowserAgent(
        instruction
    )

    asyncio.run(agent.run())