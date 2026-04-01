import re

class TextSanitizer:
    @staticmethod
    def mask_finance_pii(text: str) -> str:
        """
        对金融敏感信息进行正则脱敏。
        """
        # 1. 屏蔽 16-19 位银行卡号
        text = re.sub(r'\d{16,19}', '[BANK_ACCOUNT_REDACTED]', text)
        # 2. 屏蔽 18 位身份证号
        text = re.sub(r'\d{18}|\d{17}[Xx]', '[ID_REDACTED]', text)
        # 3. 屏蔽手机号
        text = re.sub(r'1[3-9]\d{9}', '[PHONE_REDACTED]', text)
        return text

    @staticmethod
    def mask_specific_clients(text: str, client_names: list) -> str:
        """
        屏蔽特定的高净值客户姓名。
        """
        for name in client_names:
            text = text.replace(name, "[CLIENT_REDACTED]")
        return text