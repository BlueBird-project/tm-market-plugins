### Configuration Parameters



docker-compose -f .\compose\local.yaml --env-file .\resources\.env --env-file .\resources\env\.env.contract build cm-service


docker-compose -f .\compose\local.yaml --env-file .\resources\.env --env-file .\resources\env\.env.contract build cm-service --no-cache