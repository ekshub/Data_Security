#ifndef LAB2_COMMON_HPP
#define LAB2_COMMON_HPP

#include <cstdint>

#include <libff/common/default_types/ec_pp.hpp>
#include <libsnark/common/default_types/r1cs_gg_ppzksnark_pp.hpp>
#include <libsnark/gadgetlib1/pb_variable.hpp>
#include <libsnark/relations/constraint_satisfaction_problems/r1cs/r1cs.hpp>
#include <libsnark/zk_proof_systems/ppzksnark/r1cs_gg_ppzksnark/r1cs_gg_ppzksnark.hpp>

using namespace libsnark;

typedef libff::Fr<default_r1cs_gg_ppzksnark_pp> FieldT;

const long PUBLIC_OUT = 35;

inline void init_params()
{
    default_r1cs_gg_ppzksnark_pp::init_public_params();
}

// Build the R1CS circuit for proving knowledge of x such that:
//     x^3 + x + 5 = out
// Here out is public and fixed to 35. If secret_x is not nullptr, the
// prover's private witness values are also assigned.
inline protoboard<FieldT> build_protoboard(const long *secret_x)
{
    init_params();

    protoboard<FieldT> pb;

    pb_variable<FieldT> out;
    pb_variable<FieldT> x;
    pb_variable<FieldT> w1;
    pb_variable<FieldT> w2;

    // Public variables must be allocated first.
    out.allocate(pb, "out");
    x.allocate(pb, "x");
    w1.allocate(pb, "w1");
    w2.allocate(pb, "w2");

    pb.set_input_sizes(1);
    pb.val(out) = FieldT(PUBLIC_OUT);

    // w1 = x * x
    pb.add_r1cs_constraint(r1cs_constraint<FieldT>(x, x, w1));

    // w2 = w1 * x = x^3
    pb.add_r1cs_constraint(r1cs_constraint<FieldT>(w1, x, w2));

    // out = w2 + x + 5
    pb.add_r1cs_constraint(
        r1cs_constraint<FieldT>(w2 + x + FieldT(5), FieldT::one(), out));

    if (secret_x != nullptr) {
        const FieldT x_value = FieldT(*secret_x);
        pb.val(x) = x_value;
        pb.val(w1) = x_value * x_value;
        pb.val(w2) = pb.val(w1) * x_value;
    }

    return pb;
}

#endif
