box=[24, 91, 42, 108, 35]  
cc=len(box)             
a=box[0]                    
i = 1                  
while i<cc:                
    if  box[i] > a:        
         a = box[i]         
    i=i+1                          
print("最大数为:", a)      
