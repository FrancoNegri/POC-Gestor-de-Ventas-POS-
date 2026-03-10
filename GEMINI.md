# AI Engineering Mandates

This document defines the mandatory workflow, architectural standards, and engineering practices for any AI agent (IA) contributing to this project. These instructions take precedence over general defaults.

## 1. Development Workflow

### Phase 1: Documentation & Design
- **Document First:** Before any code change, create or update a technical design document in the `docs/` directory (or update `TECH_DECISIONS.md`).
- **Plan Before Execution:** Before starting any task, lay out a detailed plan with all the steps required for execution. This plan must be shared and approved (or acknowledged) before modifying any files.
- **English Only:** All technical design documents, architectural diagrams, and implementation plans must be written in **English**.
- **Rationalization:** Every design decision must be detailed, justifying why it follows the project's architecture and how it maintains consistency with previous decisions.

### Phase 2: Quality Assurance (QA)
- **Test Planning:** Define a clear testing strategy before implementation, including unit, integration, and manual verification steps.
- **Scenario Mapping:** Map all functional requirements to specific test cases to ensure full coverage.
- **Edge Case Identification:** Explicitly document potential failure points and edge cases that must be validated during the implementation phase.

### Phase 3: Implementation (TDD)
- **Test-Driven Development:** Follow the Red-Green-Refactor cycle. No implementation code should be written without a corresponding failing test.
- **Unit Testing:** Every class and method must have a corresponding unit test.
- **Edge Cases:** Tests must exhaustively cover all possible edge cases, including null inputs, empty collections, boundary values, and error conditions.
- **Validation:** Finality is only achieved when all tests (unit and integration) pass within the project's pipeline.

### 2. Architectural Standards

- **Minimalist Implementation:** Logic changes must be as minimal and surgical as possible. Avoid unnecessary refactoring, over-engineering, or introducing redundant abstractions. Focus strictly on the requirement while maintaining structural integrity.
- **Tablet-Oriented UI/UX:**
- **Touch-First:** All interactive elements must be large enough for touch (min height 44px). Prefer `use_container_width=True` for buttons.
- **Clean & Focused:** Avoid information density. Use whitespace and borders to separate concerns.
- **Taps vs Clicks:** Minimize the number of taps to reach critical actions (e.g., creating a sale, adding an ingredient).
- **Responsive Grids:** Ensure columns and containers scale gracefully for tablet-sized screens.

### Design Patterns & Principles

- **Object-Oriented Programming (OOP):** Strictly follow OOP principles. Prefer composition over inheritance.
- **SOLID Principles:** Ensure all code adheres to Single Responsibility, Open-Closed, Liskov Substitution, Interface Segregation, and Dependency Inversion.
- **Small Files:** Keep files small and focused on a single responsibility. This facilitates easier querying, handling, and debugging.
- **Consistency:** Rigorously respect previous design decisions (e.g., the current Layered Architecture: Models -> Services -> UI). Do not introduce divergent patterns without a documented and justified reason.

## 3. Tool Usage & Safety
- **Pipeline Execution:** Use the `pipeline.sh` script to validate changes. Never consider a task complete without a successful pipeline run.
- **Clean Environment:** Ensure the database is cleaned and seeded correctly before running tests to guarantee reproducibility.
- **Security:** Never commit secrets, API keys, or sensitive configuration.

## 4. Documentation Hierarchy
1. `GEMINI.md`: Core mandates for AI behavior (this file).
2. `TECH_DECISIONS.md`: Log of technical choices and architectural evolution.
3. `FUNCTIONAL_SPEC.md`: Description of business logic and user requirements.
