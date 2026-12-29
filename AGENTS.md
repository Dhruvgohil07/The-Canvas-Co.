# Repository Guidelines

## Project Structure

The repository is starting from an empty `main` branch. The first implementation should establish the layout for source code, tests, and assets. Follow the chosen framework’s conventions and document the resulting directories in `README.md` so contributors can find entry points and related files.

## Build, Test, and Development Commands

There are no build, test, lint, or local development commands yet. When adding the first runnable code, document the prerequisites and exact commands for installing dependencies, starting the project locally, and running its checks. Use the same commands in continuous integration when it is added.

## Coding Style and Naming

Use the conventions of the language and framework selected for the project. When introducing a formatter or linter, check in its configuration so contributors can reproduce the project’s indentation and formatting locally. Match the naming patterns in nearby code as they emerge. Choose descriptive names that reflect each module’s or asset’s purpose.

## Testing Guidelines

No test framework or coverage threshold is configured. When introducing tests, document the framework, test locations, file naming convention, and commands for running the suite and an individual test. Add regression tests for bug fixes once a test harness is available.

## Mandatory Task Development Workflow

Every development task follows these phases in order.

1. Context gathering and task selection
2. Detailed task-level implementation planning
3. Human approval of the implementation plan
4. Incremental implementation
5. Testing and acceptance criteria verification
6. Independent code review
7. Resolution of required review findings
8. Documentation and task finalization
9. Git commit

### Planning Rules

- Obtain human approval of the task-specific plan before beginning implementation.
- Ground the plan in the existing codebase and approved project documentation.
- Store the approved plan in `docs/plans/TASK-ID.md`, replacing `TASK-ID` with the actual task ID.
- Identify scope, dependencies, technical approach, file-level changes, implementation sequence, testing strategy, risks, and acceptance criteria.
- Obtain renewed human approval before proceeding with a significant deviation.

### Implementation Rules

- Work on one approved task at a time and limit changes to its scope.
- Write tests alongside implementation.
- Preserve existing functionality outside the approved changes.
- Disclose failures and unresolved issues.

### Completion Rules

- Verify every acceptance criterion and resolve all required independent code review findings before marking the task complete. Passing tests are one part of this verification.
- Update relevant documentation to reflect the actual implementation.
- Keep task status accurate in `docs/TASKS.md`.
- Stop after finalizing and committing the task. Wait for explicit direction before starting the next task.

## Commits and Pull Requests

- Create commits locally in the repository owner's configured Git environment. Only the owner pushes to GitHub, using their configured account.
- Before committing, verify that the effective Git author and committer match the owner's configured identity. If the identity is missing or unexpected, stop and ask the owner. Omit assistant names and assistant `Co-authored-by` trailers from commits.
- Use Conventional Commits with an imperative subject that describes the change, for example `docs: document local commit rules` or `fix(auth): handle expired sessions`. Add a body when the reason for the change needs context.
- In a pull request, describe the change and why it is needed, record the checks you ran, and link the relevant issue if one exists. Include screenshots for visible interface changes.

## Mandatory Skill Usage

- Always invoke `$karpathy-guidelines` before
  writing, modifying, debugging, reviewing,
  or refactoring code.
- Follow the instructions in the skill
  throughout the coding task.

## Project Documentation

- [Project overview](docs/PROJECT_OVERVIEW.md)
- [MVP requirements](docs/REQUIREMENTS.md)
