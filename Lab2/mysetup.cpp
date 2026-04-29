#include <fstream>
#include <iostream>

#include "common.hpp"

int main()
{
    protoboard<FieldT> pb = build_protoboard(nullptr);
    const r1cs_constraint_system<FieldT> constraint_system =
        pb.get_constraint_system();

    std::cout << "Number of R1CS constraints: "
              << constraint_system.num_constraints() << std::endl;
    std::cout << "Number of public inputs: " << pb.primary_input().size()
              << std::endl;

    const r1cs_gg_ppzksnark_keypair<default_r1cs_gg_ppzksnark_pp> keypair =
        r1cs_gg_ppzksnark_generator<default_r1cs_gg_ppzksnark_pp>(
            constraint_system);

    std::ofstream pk("pk.raw", std::ios_base::out);
    pk << keypair.pk;
    pk.close();

    std::ofstream vk("vk.raw", std::ios_base::out);
    vk << keypair.vk;
    vk.close();

    std::cout << "Setup finished. Wrote pk.raw and vk.raw." << std::endl;
    return 0;
}
