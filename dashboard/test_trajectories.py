import copy,unittest
from .trajectories import validate,read,listing
class Histories(unittest.TestCase):
    def fixture(self):return dict(kind='ode',time=[0.,.1,.2],trajectory_units=dict(time='s',pressure='mmHg',volume='mL',flow='mL/s'),numerical_status=[{'success':True}],pressure=[[1.]*3 for _ in range(6)],volume=[[2.]*3 for _ in range(6)],flow=[[-1.,0.,1.] for _ in range(6)])
    def test_signed_histories(self):self.assertEqual(validate(self.fixture())['flow'][2][0],-1.)
    def test_bad_data(self):
        for key,value in [('time',[0,0,1]),('flow',[[0]]),('kind','estimate'),('numerical_status',[{'success':False}]),('trajectory_units',{})]:
            d=self.fixture();d[key]=value
            with self.assertRaises(ValueError):validate(d)
        d=self.fixture();d['pressure'][0][0]=float('nan')
        with self.assertRaises(ValueError):validate(d)
    def test_saved_and_boundaries(self):
        for item in listing():self.assertEqual(read(item['id'])['kind'],'ode')
        with self.assertRaises(ValueError):read('../private_reference.json')
if __name__=='__main__':unittest.main()
