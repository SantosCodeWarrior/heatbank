# include<iostream.h>
void main()
{
	int a[100],i,n,b[100],large,j;
	cout<<"Enter the size of the array";
	cin>>n;
	for(i=0;i<n;i++)
	{
		cin>>a[i];
	}
	for(i=1;i<n;i++)
	{
		if(a[i]>large)
			large=a[i];
	}
	for(i=0;i<n;i++)
	{
		b[i]=a[i];
		sum=a[i]
		for(j=i+1;j<n;j++)
		{
			sum=sum+a[j];
			if(sum>b[i])
				b[i]=sum;
		}
	}
	large=b[0];
	for(i=1;i<n;i++)
	{
		if(b[i]>large)
			large=b[i]
	}
	cout<<"largest sum is: "<<large;
}