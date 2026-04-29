#include <fstream>
#include <iostream>

#include "common.hpp"

int main()
{
    init_params();

    r1cs_gg_ppzksnark_verification_key<default_r1cs_gg_ppzksnark_pp> vk;
    std::ifstream vk_file("vk.raw", std::ios_base::in);
    if (!vk_file) {
        std::cerr << "Cannot open vk.raw. Please run ./mysetup first."
                  << std::endl;
        return 1;
    }
    vk_file >> vk;
    vk_file.close();

    r1cs_gg_ppzksnark_proof<default_r1cs_gg_ppzksnark_pp> proof;
    std::ifstream proof_file("proof.raw", std::ios_base::in);
    if (!proof_file) {
        std::cerr << "Cannot open proof.raw. Please run ./myprove first."
                  << std::endl;
        return 1;
    }
    proof_file >> proof;
    proof_file.close();

    protoboard<FieldT> pb = build_protoboard(nullptr);

    const bool verified =
        r1cs_gg_ppzksnark_verifier_strong_IC<default_r1cs_gg_ppzksnark_pp>(
            vk, pb.primary_input(), proof);

    std::cout << "Public out = " << PUBLIC_OUT << std::endl;
    std::cout << "Verification result: " << (verified ? 1 : 0) << std::endl;
    return verified ? 0 : 1;
}
