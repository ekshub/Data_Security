#include <fstream>
#include <iostream>

#include "common.hpp"

int main(int argc, char **argv)
{
    init_params();

    long secret_x = 3;
    if (argc > 1) {
        secret_x = std::stol(argv[1]);
    }

    r1cs_gg_ppzksnark_proving_key<default_r1cs_gg_ppzksnark_pp> pk;
    std::ifstream pk_file("pk.raw", std::ios_base::in);
    if (!pk_file) {
        std::cerr << "Cannot open pk.raw. Please run ./mysetup first."
                  << std::endl;
        return 1;
    }
    pk_file >> pk;
    pk_file.close();

    protoboard<FieldT> pb = build_protoboard(&secret_x);
    if (!pb.is_satisfied()) {
        std::cerr << "Witness does not satisfy x^3 + x + 5 = " << PUBLIC_OUT
                  << ". x = " << secret_x << std::endl;
        return 1;
    }

    const r1cs_gg_ppzksnark_proof<default_r1cs_gg_ppzksnark_pp> proof =
        r1cs_gg_ppzksnark_prover<default_r1cs_gg_ppzksnark_pp>(
            pk, pb.primary_input(), pb.auxiliary_input());

    std::ofstream proof_file("proof.raw", std::ios_base::out);
    proof_file << proof;
    proof_file.close();

    std::cout << "Proof generated for public out = " << PUBLIC_OUT
              << " and private x = " << secret_x << "." << std::endl;
    std::cout << "Wrote proof.raw." << std::endl;
    return 0;
}
