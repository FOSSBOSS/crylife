# crylife
a cryptographic game of life. 
Conwys game of life has had numerous crypotographic musings 
over the years, and I would like to speculate one more. 

unfortunately I'll have to thinkabout how it might work. 
the game of lifw works on a binary system across a 2d array.

so the first core difference will be that this game of life will use base 26 instead of base2. 
the immediate complication is then tracking states X*Y*26.
the concept being that for an initial state (maybe we start with a binary start state)
then after some number of steps successive generations would cycle through various characters
to outout modified text to be interpreted.

in conways game of life, gliders may travers infinitely on some vector, 
but here I would like to impose some limit to the range, which the glider remains in play
by redirecting  when approaching some boundary like x=0, y=0, x=xmax or y=ymax. 
the oal would be to keep gliders traversing in the matrix unless a collisoin were 
to cause evrntual decay. 

Id like to image that an infinite series might produce polygots
