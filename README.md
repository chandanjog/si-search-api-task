# Notes
- The implementation of this project is based on the Full Stack FastAPI and PostgreSQL template - https://github.com/fastapi/full-stack-fastapi-template. This provides a solid foundation for building web applications with FastAPI and PostgreSQL with docker-compose support and CI with GitHub Actions.
- For the task at hand, I only added the functionality to the backend code along with unit tests.
- Ended up using OpenRouter API and Hugging Face APIs as the 2 agent providers.
  - https://openrouter.ai/nvidia/nemotron-3-nano-30b-a3b:free/api
  - https://huggingface.co/Qwen/Qwen3-32B
  
## Running Instructions - local environment
- Update the .env file and these variables with the keys provided in the email or register to the service and get your own API keys.
  - ```
    OPENROUTER_API_KEY=fill-me
    HF_API_KEY=fill-me
    ```
- Have Docker and Docker Compose installed on your machine.
- Clone the repository to your local machine.
- Navigate to the project directory.
- Run the following command to start the application:
  - ```docker compose watch```
    - [![API docs](img/docker-compose-watch.png)]()
- In a new terminal, tail the backend logs to see the output:
  - ```docker compose -f compose.yml logs -f --tail=100 backend```
    - [![API docs](img/docker-compose-logs.png)]()
- Visit `http://127.0.0.1:8000/docs` to access the swagger documentation and test the API endpoints.
- Authorize using the default superuser credentials:
  - Username: `admin@example.com`
  - Password: `changethis`
  - [![API docs](img/swagger-api-authenticate.png)]()
  - [![API docs](img/swagger-api-authentication-success.png)]()
- Make search API calls to test the agent functionality.
  - Both provider success
    - [![API docs](img/swagger-api-search-both-provider-success.png)]()
  - One provider success
    - [![API docs](img/swagger-api-search-one-provider-success.png)]()
  - No provider success
    - [![API docs](img/swagger-api-search-no-provider-success.png)]()

- To run the backend tests
  - ```docker compose exec backend bash scripts/tests-start.sh```
    - [![API docs](img/docker-compose-backend-tests-run-1.png)]()
    - [![API docs](img/docker-compose-backend-tests-run-2.png)]()
