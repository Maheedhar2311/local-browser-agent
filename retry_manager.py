class RetryManager:

    def __init__(self):

        self.retry_count = 0
        self.max_retry = 3

    def success(self):
        """
        Reset retry count after a successful task.
        """
        self.retry_count = 0

    def failure(self):
        """
        Increment retry count after a failed evaluation.
        """
        self.retry_count += 1

    @property
    def exceeded(self):
        """
        Check whether the retry limit has been exceeded.
        """
        return self.retry_count >= self.max_retry