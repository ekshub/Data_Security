CXX ?= g++
LIBSNARK_ROOT ?= /home/linux/libsnark
SYSROOT ?= /home/linux/.local/lab2-sysroot

CXXFLAGS += -std=c++11 -O2 -Wall
CXXFLAGS += -DBINARY_OUTPUT -DCURVE_ALT_BN128 -DMONTGOMERY_OUTPUT -DNO_PROCPS -DUSE_ASM
CXXFLAGS += -I$(LIBSNARK_ROOT)
CXXFLAGS += -I$(LIBSNARK_ROOT)/depends/libff
CXXFLAGS += -I$(LIBSNARK_ROOT)/depends/libfqfft
CXXFLAGS += -I$(SYSROOT)/usr/include
CXXFLAGS += -I$(SYSROOT)/usr/include/x86_64-linux-gnu

LDFLAGS += -L$(LIBSNARK_ROOT)/build/libsnark
LDFLAGS += -L$(LIBSNARK_ROOT)/build/depends/libff/libff
LDFLAGS += -L$(SYSROOT)/usr/lib/x86_64-linux-gnu
LDLIBS += -lsnark -lff -lgmpxx -lgmp -lcrypto -lboost_program_options -lpthread

TARGETS = mysetup myprove myverify

.PHONY: all run clean

all: $(TARGETS)

mysetup: mysetup.cpp common.hpp
	$(CXX) $(CXXFLAGS) -o $@ mysetup.cpp $(LDFLAGS) $(LDLIBS)

myprove: myprove.cpp common.hpp
	$(CXX) $(CXXFLAGS) -o $@ myprove.cpp $(LDFLAGS) $(LDLIBS)

myverify: myverify.cpp common.hpp
	$(CXX) $(CXXFLAGS) -o $@ myverify.cpp $(LDFLAGS) $(LDLIBS)

run: all
	./mysetup
	./myprove
	./myverify

clean:
	rm -f $(TARGETS) pk.raw vk.raw proof.raw
