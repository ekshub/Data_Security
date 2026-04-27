from phe import paillier
import time


def main() -> None:
    print("默认私钥大小：", paillier.DEFAULT_KEYSIZE)

    public_key, private_key = paillier.generate_paillier_keypair()
    message_list = [3.1415926, 100, -4.6e-12]

    time_start_enc = time.time()
    encrypted_message_list = [public_key.encrypt(m) for m in message_list]
    time_end_enc = time.time()
    print("加密耗时s：", time_end_enc - time_start_enc)
    print("加密数据（3.1415926）:", encrypted_message_list[0].ciphertext())

    time_start_dec = time.time()
    decrypted_message_list = [private_key.decrypt(c) for c in encrypted_message_list]
    time_end_dec = time.time()
    print("解密耗时s：", time_end_dec - time_start_dec)
    print("原始数据（3.1415926）:", decrypted_message_list[0])

    a, b, c = encrypted_message_list
    a_sum = a + 5
    a_sub = a - 3
    b_mul = b * 6
    c_div = c / -10.0

    print("a+5 密文:", a.ciphertext())
    print("a+5=", private_key.decrypt(a_sum))
    print("a-3", private_key.decrypt(a_sub))
    print("b*6=", private_key.decrypt(b_mul))
    print("c/-10.0=", private_key.decrypt(c_div))

    print((private_key.decrypt(a) + private_key.decrypt(b)) == private_key.decrypt(a + b))

    print("尝试密文乘密文 a*b：")
    try:
        _ = a * b
    except NotImplementedError as error:
        print("不支持密文乘密文，捕获到异常：", error)


if __name__ == "__main__":
    main()
