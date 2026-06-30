# Code and Test Conventions

## 1. Documentation (Sphinx & Docstrings)
All main modules, functions, class definitions, and repository methods MUST include docstrings in **Google Style** or **Sphinx reST Style**. 

### Example:
```python
def get_user_by_email(db: Session, email: str) -> User | None:
    """
    Retrieve a user from the database using their email address.

    :param db: The database session instance.
    :type db: Session
    :param email: The email address of the user.
    :type email: str
    :return: The User object if found, otherwise None.
    :rtype: User | None
    """