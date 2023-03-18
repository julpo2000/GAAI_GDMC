from glm import ivec2
from gdpc.vector_tools import Rect


# ¦a¦ ¦b¦
# ¦-¦-¦-¦
# ¦ ¦r¦ ¦
# ¦-¦-¦-¦
# ¦c¦ ¦d¦
def test_distanceVec2_1by1_corners():
    correct_distance = 2
    r = Rect(ivec2(0,0), ivec2(1,1))
    a = ivec2(ivec2(-1,1))
    b = ivec2(ivec2(1,1))
    c = ivec2(ivec2(-1,-1))
    d = ivec2(ivec2(1,-1))

    for vec in [a,b,c,d]:
        assert r.distanceToVecSquared(vec) == correct_distance

# ¦ ¦n¦ ¦
# ¦-¦-¦-¦
# ¦w¦r¦e¦
# ¦-¦-¦-¦
# ¦ ¦s¦ ¦
def test_distanceVec2_1by1_sides():
    correct_distance = 1
    r = Rect(ivec2(0,0), ivec2(1,1))
    n = ivec2(ivec2(0,1))
    e = ivec2(ivec2(1,0))
    s = ivec2(ivec2(0,-1))
    w = ivec2(ivec2(-1,0))

    for vec in [n,e,s,w]:
        assert r.distanceToVecSquared(vec) == correct_distance

# ¦a¦b¦
# ¦-¦-¦
# ¦c¦d¦
def test_distanceVec2_2by2_inside():
    correct_distance = 0
    r = Rect(ivec2(0,0), ivec2(2,2))
    a = ivec2(0,1)
    b = ivec2(1,1)
    c = ivec2(0,0)
    d = ivec2(1,0)

    for vec in [a,b,c,d]:
        assert r.distanceToVecSquared(vec) == correct_distance

def run_unit_tests():
    import unittests.vectorUtil_tests
    for i in dir(unittests.vectorUtil_tests):
        item = getattr(unittests.vectorUtil_tests,i)
        if callable(item) and i.startswith('test'):
            item()

if __name__ == '__main__':
    run_unit_tests()