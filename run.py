import os
from app import create_app

os.makedirs("instance", exist_ok=True)
app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
