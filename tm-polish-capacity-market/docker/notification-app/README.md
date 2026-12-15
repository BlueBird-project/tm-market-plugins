### Configuration Parameters



docker-compose -f .\compose\local.yaml --env-file .\resources\.env --env-file .\resources\env\.env.notification build cm-notification-service


docker-compose -f .\compose\local.yaml --env-file .\resources\.env --env-file .\resources\env\.env.notification build cm-notification-service --no-cache