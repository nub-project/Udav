# Contributing to Udav

Thank you for your interest in contributing to **Udav**!  
We appreciate every contribution, big or small, and your efforts help improve the project for everyone.

## How to Contribute

There are several ways you can contribute to **Udav**:

### 1. Reporting Issues

- If you find a bug or have a feature request, please open an issue.
- Include detailed steps to reproduce the problem and any relevant information, such as the environment or version.

### 2. Suggesting Enhancements

- If you have ideas for improving **Udav**, please describe them in a new issue.
- Include examples or use cases whenever possible.

### 3. Submitting Pull Requests

- Fork the repository and create a branch for your changes.
- Keep your changes focused on a single purpose.
- Write clear and descriptive commit messages.
- Include tests for any new functionality.
- Ensure your code follows the existing style and conventions of **Udav**.

### 4. Code Review

- Review open pull requests when possible.
- Provide constructive feedback to help maintain the quality of **Udav**.
- Be respectful and collaborative in discussions.

## Development

You need Python 3.12 or newer. The language has no third-party runtime dependencies, and there is
nothing to build or install: run it from the repository root.

```bash
python tools/udav.py test/run/greeting_function.udav
python -m unittest discover -t . -s test
```

The documentation site lives in `website/` and needs Node.js:

```bash
npm --prefix website ci
npm --prefix website run build
```

- Create a `type/description` branch from `dev` and open the pull request against `dev`.
- Commit messages are a [Conventional Commit](https://www.conventionalcommits.org) subject only.
- Do not use features newer than Python 3.12.
- A change in behaviour updates the site in Ukrainian and English.

## Guidelines

- Make sure all tests pass before submitting a pull request.
- Document any new features or changes.
- Avoid large, sweeping changes in a single pull request—smaller, incremental changes are easier to review.
- Be patient and open to feedback; maintaining a healthy, collaborative environment is important.

## Thank You!

Your contributions make **Udav** better for everyone.  
Even small fixes, documentation updates, or suggestions are highly valued.  
We look forward to your contributions and appreciate your help in making **Udav** a stronger, more reliable project.
