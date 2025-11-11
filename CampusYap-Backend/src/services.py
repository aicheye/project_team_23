from .models import db, ExampleModel

# --- Example Service ---
# Contains business logic for the ExampleModel

def create_example(name, value=0):
    """Creates and saves a new ExampleModel instance."""
    if not name:
        raise ValueError("Name cannot be empty")

    new_example = ExampleModel(placeholder_name=name, placeholder_value=value)
    db.session.add(new_example)
    db.session.commit()
    return new_example

def get_example_by_id(model_id):
    """Retrieves an ExampleModel instance by its ID."""
    return ExampleModel.query.get(model_id)

# --- Add Other Services Below ---
# def get_user_by_email(email):
#     ...
