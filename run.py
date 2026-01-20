
import os
import sys
from app import create_app

# Get the environment, default to production for deployment
flask_env = os.getenv('FLASK_ENV', 'production')

# Create the app instance that Gunicorn will use
try:
    app = create_app(flask_env)
    print(f"Flask app created successfully with environment: {flask_env}", file=sys.stderr)
except Exception as e:
    print(f"Error creating Flask app: {str(e)}", file=sys.stderr)
    raise

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=app.config.get('DEBUG', False)
    )
