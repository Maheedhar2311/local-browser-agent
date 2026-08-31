# Local Browser Agent

An intelligent **local browser automation agent** designed to understand natural language tasks, plan browser actions, interact with web pages, evaluate progress, and adapt its behavior until the requested goal is completed.

The project follows an agent-based architecture where different components are responsible for planning, navigation, state extraction, action execution, evaluation, reflection, and memory management.

---

## Overview

Traditional browser automation follows predefined scripts. This project takes a more intelligent approach by allowing an agent to reason about a task and dynamically determine the actions required to complete it.

The Local Browser Agent follows a continuous execution cycle:

```text
User Task
    ↓
Task Planning
    ↓
Browser Navigation
    ↓
DOM / State Extraction
    ↓
Action Planning
    ↓
Action Execution
    ↓
Result Evaluation
    ↓
Reflection & Retry
    ↓
Goal Completed
```

The agent observes the current browser state, determines the next action, executes it, and evaluates whether the task is progressing toward the desired goal.

---

# Features

* Natural language task execution
* Browser automation
* Dynamic task planning
* Navigation planning
* DOM and browser state extraction
* Structured action models
* Goal evaluation
* Memory management
* Reflection-based reasoning
* Retry mechanisms
* Modular architecture
* Local LLM integration
* Interactive user interface

---

# Architecture

The project is divided into multiple modules, each responsible for a specific part of the agent workflow.

```text
                    ┌─────────────────┐
                    │   User Input    │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  Task Planner   │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ Navigation      │
                    │ Planner         │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ Browser         │
                    │ Controller      │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ DOM / State     │
                    │ Extraction      │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ Action          │
                    │ Execution       │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ Task / Goal     │
                    │ Evaluation      │
                    └────────┬────────┘
                             │
                  ┌──────────┴──────────┐
                  │                     │
                  ▼                     ▼
          Goal Completed          Reflection
                  │                     │
                  ▼                     ▼
               Result              Retry / Replan
```

---

# Project Structure

```text
local-browser-agent/
│
├── llm/
│   └── LLM integration and model interaction
│
├── prompts/
│   └── Prompt templates used by the agent
│
├── tools/
│   └── Tools used for browser interaction
│
├── ui/
│   └── User interface components
│
├── action_plan_models.py
│   └── Models for representing action plans
│
├── actions.py
│   └── Browser actions and action execution
│
├── agent.py
│   └── Core agent execution logic
│
├── browser_controller.py
│   └── Browser control and interaction
│
├── dom_service.py
│   └── DOM extraction and webpage analysis
│
├── element_models.py
│   └── Models representing webpage elements
│
├── goal_evaluator.py
│   └── Evaluates whether the desired goal is achieved
│
├── main.py
│   └── Main application entry point
│
├── memory.py
│   └── Agent memory management
│
├── models.py
│   └── Common application models
│
├── navigation_models.py
│   └── Models related to navigation
│
├── navigation_planner.py
│   └── Generates browser navigation strategies
│
├── planner.py
│   └── Core planning logic
│
├── planner_models.py
│   └── Models used by the planner
│
├── prompts.py
│   └── Prompt definitions
│
├── reflection.py
│   └── Agent reflection logic
│
├── reflection_models.py
│   └── Models for reflection results
│
├── reflection_prompt.py
│   └── Prompts used during reflection
│
├── retry_manager.py
│   └── Handles retries and recovery
│
├── state_extractor.py
│   └── Extracts the current browser state
│
├── state_models.py
│   └── Browser state models
│
├── task_evaluator.py
│   └── Evaluates task progress
│
├── task_models.py
│   └── Task-related data models
│
├── task_planner.py
│   └── Breaks user tasks into executable steps
│
├── transition.py
│   └── Manages state transitions
│
├── transition_models.py
│   └── Models for agent transitions
│
└── requirements.txt
    └── Python dependencies
```

---

# How It Works

The Local Browser Agent operates through an iterative decision-making process.

## 1. Task Input

The user provides a task in natural language.

For example:

```text
Search for a specific topic on Google and collect the required information.
```

The task is passed to the agent for processing.

---

## 2. Task Planning

The agent analyzes the user's request and determines the steps required to complete it.

The task may be divided into smaller actions such as:

```text
1. Open the browser
2. Navigate to a search engine
3. Enter the search query
4. Analyze the results
5. Select the appropriate result
6. Extract the required information
```

This planning process allows the agent to handle complex tasks systematically.

---

## 3. Browser Navigation

The navigation planner determines how the browser should move from the current state to the next required state.

The browser controller is responsible for executing navigation operations.

Possible operations include:

* Opening a webpage
* Navigating to a URL
* Moving between pages
* Interacting with browser elements

---

## 4. DOM and State Extraction

Once a webpage is loaded, the agent analyzes the current page.

The DOM service and state extractor help identify:

* Available elements
* Buttons
* Input fields
* Links
* Text content
* Current page state

The extracted information provides the agent with an understanding of the environment before performing the next action.

---

## 5. Action Planning

Based on the task and the current browser state, the agent determines the next action.

Examples include:

```text
CLICK
TYPE
SCROLL
NAVIGATE
SELECT
```

The action plan is represented using structured models so that the agent can reliably execute browser interactions.

---

## 6. Action Execution

The selected action is executed through the browser controller.

For example:

```text
Action: TYPE
Target: Search Input
Value: Local Browser Agents
```

The browser automation layer performs the required interaction.

---

## 7. Task Evaluation

After every important action, the agent evaluates the result.

The evaluator determines:

* Whether the action was successful
* Whether the browser state changed as expected
* Whether the task is progressing
* Whether the final goal has been achieved

This creates a feedback loop rather than relying on a fixed sequence of browser commands.

---

## 8. Reflection

If an action does not produce the expected result, the agent performs reflection.

The reflection component analyzes:

```text
What was attempted?
What was expected?
What actually happened?
Why did the action fail?
What should be attempted next?
```

Based on this analysis, the agent can modify its strategy.

---

## 9. Retry and Recovery

The retry manager handles situations where an action fails.

Instead of immediately terminating the process, the agent can:

1. Re-evaluate the current state
2. Generate an alternative plan
3. Retry the action
4. Continue execution

This improves the robustness of the agent.

---

# Agent Execution Loop

The core logic of the system can be represented as:

```python
while not goal_completed:

    current_state = extract_browser_state()

    plan = create_plan(task, current_state)

    action = determine_next_action(plan)

    execute_action(action)

    evaluation = evaluate_result()

    if evaluation.success:
        update_memory()
    else:
        reflect_on_failure()
        retry_or_replan()
```

This loop continues until the agent successfully completes the requested goal or reaches its execution limits.

---

# Installation

## 1. Clone the Repository

```bash
git clone https://github.com/Maheedhar2311/local-browser-agent.git
```

Navigate to the project directory:

```bash
cd local-browser-agent
```

---

## 2. Create a Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Running the Application

Run the main application using:

```bash
python main.py
```

Depending on the configured user interface and browser setup, the application will initialize the Local Browser Agent and begin accepting tasks.

---

# Example Workflow

Consider the task:

```text
Search Google for information about artificial intelligence.
```

The agent workflow may proceed as follows:

### Step 1: Understand the Task

The agent interprets the user's request.

```text
Goal:
Find information about artificial intelligence using Google.
```

### Step 2: Create a Plan

```text
1. Open Google
2. Locate the search bar
3. Enter the search query
4. Submit the search
5. Analyze search results
6. Collect relevant information
```

### Step 3: Execute Actions

The agent interacts with the browser according to the generated plan.

### Step 4: Evaluate Results

The agent checks whether the search results have been successfully obtained.

### Step 5: Complete the Task

Once the required information is available, the agent returns the result.

---

# Key Components

## Agent

The agent is the central orchestration component.

It coordinates:

* Planning
* State extraction
* Action execution
* Evaluation
* Reflection
* Retry handling

---

## Planner

The planner converts a high-level user request into a structured sequence of operations.

It helps the agent decide:

```text
What should be done next?
```

---

## Browser Controller

The browser controller acts as the interface between the agent and the browser.

It is responsible for performing browser operations.

---

## DOM Service

The DOM service analyzes the current webpage and extracts information about available elements.

This helps the agent understand what interactions are possible.

---

## State Extractor

The state extractor creates a structured representation of the current browser state.

The state may include:

* Current URL
* Available elements
* Page content
* Navigation context
* Interaction state

---

## Task Evaluator

The task evaluator determines whether the agent is progressing toward the requested goal.

---

## Goal Evaluator

The goal evaluator verifies whether the final objective has been successfully completed.

---

## Reflection Module

The reflection module helps the agent learn from unsuccessful actions during execution.

It enables the agent to reconsider its strategy and generate alternative actions.

---

## Memory

The memory component stores relevant information during execution.

This allows the agent to maintain context while completing multi-step tasks.

---

# Technologies

The project is built primarily using:

* Python
* Local Language Models
* Browser Automation
* DOM Processing
* Structured Data Models
* Agent-Based Planning
* Reflection and Evaluation Systems

---

# Advantages of the Approach

## Dynamic Execution

The agent does not depend entirely on predefined browser scripts.

It can evaluate the current state and determine actions dynamically.

## Modular Design

Each major responsibility is separated into individual components.

This makes the project easier to maintain and extend.

## Failure Recovery

The reflection and retry mechanisms allow the agent to recover from unsuccessful actions.

## Goal-Oriented Execution

The system continuously evaluates whether it is moving toward the user's requested objective.

## Local Execution

The architecture supports local execution and integration with locally configured language models.

---

# Future Improvements

Potential improvements include:

* Support for more complex browser interactions
* Improved long-term memory
* Multi-agent collaboration
* Better error recovery
* Parallel task execution
* Enhanced browser element detection
* Support for additional browsers
* Improved task visualization
* Execution history and analytics
* Human-in-the-loop approval mechanisms
* More advanced local LLM models

---

# Contributing

Contributions are welcome.

To contribute:

1. Fork the repository.
2. Create a new branch.

```bash
git checkout -b feature-name
```

3. Make the required changes.
4. Commit your changes.

```bash
git commit -m "Add feature"
```

5. Push the branch.

```bash
git push origin feature-name
```

6. Create a Pull Request.


