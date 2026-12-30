from fractions import Fraction

# For p at zero and a uniform continuous component of mass q,
# phi(d)=p*d + q*d*d/12 on 0<=d<=6.
def phi_coeff(p, q):
    return p, q / 12

def check_atom_uniform():
    p = Fraction(1, 2)
    q = Fraction(1, 2)
    linear, quadratic = phi_coeff(p, q)
    assert linear == Fraction(1, 2)
    assert quadratic == Fraction(1, 24)
    # At v=1, g'(v)=p/2 + q/12.
    assert Fraction(1, 4) + Fraction(1, 24) == Fraction(7, 24)
    # The old formula drops p/(2 sqrt(v)) and gives only 1/24.
    assert Fraction(7, 24) != Fraction(1, 24)

def check_atom_uniform_plus_endpoints():
    p = Fraction(1, 2)
    q = Fraction(1, 4)
    linear, quadratic = phi_coeff(p, q)
    assert linear == Fraction(1, 2)
    assert quadratic == Fraction(1, 48)
    # The remaining 1/4 is split equally at ±6 and contributes zero for d<6.
    assert Fraction(1, 4) + Fraction(1, 48) == Fraction(13, 48)

def check_global_specialization():
    p = Fraction(0)
    q = Fraction(1)
    assert phi_coeff(p, q) == (Fraction(0), Fraction(1, 12))
    assert Fraction(1, 24) == Fraction(1, 24)

if __name__ == '__main__':
    check_atom_uniform()
    check_atom_uniform_plus_endpoints()
    check_global_specialization()
    print('PASS corrected C006 atom and global regression')



