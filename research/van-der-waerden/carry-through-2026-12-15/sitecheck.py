import sys, subprocess
sys.path.insert(0,'/home/claude/leaps-in-bounds/scripts')
from certificates.families.van_der_waerden import has_monochromatic_ap_by_modulus
gen,rows,q,k=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
s=subprocess.run([sys.executable,gen,'--prefix',rows],capture_output=True,text=True).stdout.replace('\n','')
print(gen.split('-lower')[0], f'{len(s):,} integers, site checker by modulus {q}: monochromatic {k}-AP found = {has_monochromatic_ap_by_modulus(s,k,q)}')
