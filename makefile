
setup:
	@touch .env
	@echo "AWS_ACCESS_KEY=" >> .env
	@echo "AWS_SECRET_ACCESS_KEY=" >> .env
	@echo "AWS_SESSION_TOKEN=" >> .env
	@echo "TABLE_BUCKET_ARN=" >> .env