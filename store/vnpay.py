import hashlib
import hmac
import urllib.parse

class vnpay:
    requestData = {}
    responseData = {}

    def get_payment_url(self, vnpay_payment_url, secret_key):
        inputData = sorted(self.requestData.items())
        queryString = ''
        seq = 0
        for key, val in inputData:
            if seq == 1:
                queryString = queryString + "&" + key + '=' + urllib.parse.quote(str(val), safe='')
            else:
                seq = 1
                queryString = key + '=' + urllib.parse.quote(str(val))

        hashValue = self.__hmac_sha512(secret_key, queryString)
        print("\n=== DEBUG VNPAY ===")
        print("1. QUERY STRING:", queryString)
        print("2. HASH VALUE:", hashValue)
        print("===================\n")
        return vnpay_payment_url + "?" + queryString + '&vnp_SecureHash=' + hashValue

    def validate_response(self, secret_key):
        vnp_SecureHash = self.responseData.get('vnp_SecureHash')
        if 'vnp_SecureHash' in self.responseData:
            self.responseData.pop('vnp_SecureHash')
        if 'vnp_SecureHashType' in self.responseData:
            self.responseData.pop('vnp_SecureHashType')
            
        inputData = sorted(self.responseData.items())
        hasData = ''
        seq = 0
        for key, val in inputData:
            if str(key).startswith('vnp_'):
                if seq == 1:
                    hasData = hasData + "&" + str(key) + '=' + urllib.parse.quote(str(val), safe='')
                else:
                    seq = 1
                    hasData = str(key) + '=' + urllib.parse.quote(str(val))
        hashValue = self.__hmac_sha512(secret_key, hasData)
        return vnp_SecureHash == hashValue

    @staticmethod
    def __hmac_sha512(secret_key, data):
        return hmac.new(secret_key.encode('utf-8'), data.encode('utf-8'), hashlib.sha512).hexdigest()