const getUsers = (req, res) => {
    const users=[
        {id:1,name:"Thanu",email:"gollathanusree0@gmail.com",age:20},
        {id:2,name:"Ravi",email:"ravi@gmail.com",age:22},
        {id:3,name:"Triveni",email:"gollatriveni0@gmail.com",age:30},

    ];
        res.json(users);
};

module.exports = { getUsers };