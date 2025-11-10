# Contributing to NaijaTalentHub

Thank you for your interest in contributing to NaijaTalentHub! We're building a world-class job platform to empower Nigerian youth, and your contributions can make a real difference.

## 🎯 Ways to Contribute

### 1. **Code Contributions**
- Bug fixes
- New features
- Performance improvements
- Code refactoring
- Test coverage improvements

### 2. **Documentation**
- Improve README and guides
- Add code comments
- Create tutorials and examples
- Translate documentation

### 3. **Nigerian Job Market Data**
- Add new job platforms
- Update company information
- Improve location mapping
- Enhance industry classifications

### 4. **Testing & Bug Reports**
- Report bugs with detailed information
- Test new features
- Improve test coverage
- Performance testing

### 5. **Design & UX**
- UI/UX improvements
- Mobile app enhancements
- Accessibility improvements
- Nigerian cultural considerations

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Git
- Basic understanding of Flask and web development
- Familiarity with Nigerian job market (helpful but not required)

### Setting Up Development Environment

1. **Fork the Repository**
   ```bash
   # Fork on GitHub, then clone your fork
   git clone https://github.com/YOUR_USERNAME/NaijaTalentHub.git
   cd NaijaTalentHub
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set Up Environment Variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Initialize Database**
   ```bash
   python -c "from app import app, db; app.app_context().push(); db.create_all()"
   ```

6. **Run Development Server**
   ```bash
   python app.py
   ```

7. **Create a Branch**
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/your-bug-fix
   ```

## 📝 Coding Standards

### Python Style Guide
- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Use meaningful variable and function names
- Write docstrings for functions and classes
- Maximum line length: 120 characters
- Use type hints where appropriate

### Example:
```python
def calculate_job_match_score(user_profile: dict, job_listing: dict) -> float:
    """
    Calculate match score between user profile and job listing.
    
    Args:
        user_profile: Dictionary containing user's skills and preferences
        job_listing: Dictionary containing job requirements and details
        
    Returns:
        Match score between 0.0 and 100.0
    """
    # Implementation
    pass
```

### HTML/CSS Guidelines
- Use semantic HTML5 elements
- Follow Bootstrap conventions
- Maintain mobile-first responsive design
- Ensure accessibility (WCAG 2.1)

### JavaScript Guidelines
- Use ES6+ features
- Write clean, readable code
- Add comments for complex logic
- Handle errors gracefully

## 🔄 Development Workflow

### 1. **Before Starting**
- Check existing issues and pull requests
- Discuss major changes in an issue first
- Make sure tests pass locally

### 2. **Making Changes**
- Write clean, maintainable code
- Follow coding standards
- Add tests for new features
- Update documentation as needed

### 3. **Committing**
Use clear, descriptive commit messages:
```bash
# Good commit messages
git commit -m "Add Nigerian state validation to profile form"
git commit -m "Fix job matching algorithm for remote positions"
git commit -m "Update CV builder to support NYSC information"

# Bad commit messages
git commit -m "fix bug"
git commit -m "updates"
git commit -m "changes"
```

### Commit Message Format:
```
<type>: <short summary>

<optional detailed description>

<optional footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Test additions or changes
- `chore`: Maintenance tasks

### 4. **Testing**
```bash
# Run tests
python -m pytest

# Check code coverage
pytest --cov=app tests/

# Lint code
flake8 .
```

### 5. **Submitting Pull Request**

1. **Push to Your Fork**
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Create Pull Request**
   - Go to GitHub and create a PR
   - Fill in the PR template
   - Link related issues
   - Add screenshots for UI changes

3. **PR Template**
   ```markdown
   ## Description
   Brief description of changes
   
   ## Type of Change
   - [ ] Bug fix
   - [ ] New feature
   - [ ] Breaking change
   - [ ] Documentation update
   
   ## Testing
   Describe tests performed
   
   ## Screenshots (if applicable)
   Add screenshots here
   
   ## Checklist
   - [ ] Code follows style guidelines
   - [ ] Tests added/updated
   - [ ] Documentation updated
   - [ ] No breaking changes
   ```

## 🧪 Testing Guidelines

### Writing Tests
- Write tests for all new features
- Maintain test coverage above 80%
- Test edge cases and error conditions
- Use descriptive test names

### Example Test:
```python
def test_nigerian_cv_builder_includes_nysc_status():
    """Test that CV builder includes NYSC status for Nigerian profiles."""
    profile = {
        'name': 'Test User',
        'nysc_status': 'Completed',
        'nysc_year': '2020'
    }
    cv = build_nigerian_cv(profile)
    assert 'NYSC' in cv
    assert 'Completed' in cv
    assert '2020' in cv
```

## 📚 Documentation Guidelines

### Code Documentation
- Write clear docstrings for all functions and classes
- Explain complex algorithms and business logic
- Add inline comments for non-obvious code
- Update README when adding new features

### User Documentation
- Write clear, step-by-step guides
- Include screenshots and examples
- Consider Nigerian users' context
- Translate key documentation to local languages

## 🌍 Nigerian Context Considerations

When contributing, please consider:

### Cultural Sensitivity
- Understand Nigerian business culture
- Use appropriate local terminology
- Consider diverse Nigerian ethnic groups
- Respect religious and cultural differences

### Technical Context
- Account for varying internet connectivity
- Optimize for mobile devices (popular in Nigeria)
- Support common Nigerian payment methods
- Consider local data costs

### Job Market Knowledge
- Understand Nigerian employment landscape
- Know major industries (Oil & Gas, Banking, Tech, etc.)
- Recognize local qualifications and certifications
- Consider NYSC requirements for graduates

## 🐛 Bug Reports

### Before Submitting
1. Check if bug already reported
2. Use latest version of code
3. Gather relevant information

### Bug Report Template
```markdown
**Describe the bug**
Clear description of the bug

**To Reproduce**
Steps to reproduce:
1. Go to '...'
2. Click on '...'
3. See error

**Expected behavior**
What should happen

**Screenshots**
Add screenshots if applicable

**Environment:**
- OS: [e.g., Windows 10]
- Browser: [e.g., Chrome 96]
- Python Version: [e.g., 3.9]

**Additional context**
Any other relevant information
```

## 💡 Feature Requests

### Feature Request Template
```markdown
**Is your feature request related to a problem?**
Clear description of the problem

**Describe the solution you'd like**
What you want to happen

**Nigerian Job Market Context**
How this helps Nigerian youth

**Describe alternatives you've considered**
Other solutions considered

**Additional context**
Screenshots, mockups, examples
```

## 🤝 Code Review Process

### For Contributors
- Respond to feedback promptly
- Be open to suggestions
- Make requested changes
- Keep PR scope focused

### For Reviewers
- Be respectful and constructive
- Explain reasoning for changes
- Approve when ready
- Test changes locally

## 🎉 Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Credited in release notes
- Acknowledged in documentation
- Given special Discord role (when available)

## 📧 Getting Help

### Communication Channels
- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General questions and ideas
- **Email**: hello@naijatalent.com
- **Discord**: NaijaTalent Community (coming soon)

### Questions?
Don't hesitate to ask! We're here to help:
- Open an issue with [Question] tag
- Reach out via email
- Join community discussions

## 📜 Code of Conduct

### Our Pledge
We are committed to providing a welcoming and inclusive environment for all contributors, regardless of:
- Age
- Body size
- Disability
- Ethnicity
- Gender identity and expression
- Level of experience
- Nationality
- Personal appearance
- Race
- Religion
- Sexual identity and orientation

### Our Standards

**Positive Behavior:**
- Using welcoming and inclusive language
- Being respectful of differing viewpoints
- Gracefully accepting constructive criticism
- Focusing on what's best for the community
- Showing empathy towards others

**Unacceptable Behavior:**
- Trolling, insulting comments, personal attacks
- Public or private harassment
- Publishing others' private information
- Unprofessional conduct

### Enforcement
Violations may result in:
1. Warning
2. Temporary ban
3. Permanent ban

Report violations to: hello@naijatalent.com

## 🙏 Thank You!

Thank you for contributing to NaijaTalentHub! Together, we're empowering Nigerian youth and transforming the job search experience.

**Every contribution matters** - from fixing typos to adding major features. We appreciate your time and effort in making this platform better for Nigerian youth.

---

*"Empowering Nigerian Youth, One Contribution at a Time"* 🇳🇬✨
