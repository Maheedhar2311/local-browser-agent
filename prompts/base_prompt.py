class BasePrompt:

    @staticmethod
    def rules():

        return """
Return ONLY valid JSON.

Never explain.

Never use markdown.

Never use ```json.

Never output anything except JSON.
"""