from decimal import Decimal
valid=53679359; water=62222; developed=sum([350372,144083,36204,4794]); land=valid-water
p_all=developed/valid*100; p_land=developed/land*100
print(developed,land,p_all,p_land,p_land-p_all, 'areas',developed*900/1e6,valid*900/1e6,land*900/1e6,water*900/1e6)
