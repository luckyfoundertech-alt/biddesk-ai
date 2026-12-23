import React from "react";
import { SafeAreaView, ScrollView, StatusBar, Text, View } from "react-native";
const cards = [
 ["Tender discovery","GeM • CPPP • State Government"],
 ["AI eligibility","Review criteria, EMD, turnover and experience"],
 ["Document vault","Keep business documents ready and track expiry"],
 ["BOQ calculator","Estimate cost, tax and margin"],
 ["Bid workspace","Prepare checklists and review bid documents"]
];
export default function App(){
 return <SafeAreaView style={{flex:1,backgroundColor:"#f5f7fb"}}><StatusBar barStyle="dark-content"/><ScrollView contentContainerStyle={{padding:22}}>
  <Text style={{fontSize:23,fontWeight:"800",color:"#172033"}}>◈ BidDesk AI</Text>
  <Text style={{color:"#2457b8",fontWeight:"700",marginTop:26}}>TENDER INTELLIGENCE FOR INDIA</Text>
  <Text style={{fontSize:34,fontWeight:"800",color:"#172033",marginTop:10}}>Prepare your next bid with clarity.</Text>
  <Text style={{fontSize:15,color:"#667085",lineHeight:23,marginTop:12}}>Discover opportunities, understand tender requirements and organize your bid preparation in one place.</Text>
  {cards.map(([title,desc])=><View key={title} style={{backgroundColor:"white",borderRadius:15,padding:18,marginTop:15,borderWidth:1,borderColor:"#e6eaf1"}}><Text style={{fontSize:17,fontWeight:"800",color:"#172033"}}>{title}</Text><Text style={{color:"#667085",marginTop:7,lineHeight:21}}>{desc}</Text></View>)}
  <Text style={{color:"#667085",fontSize:12,marginTop:25,lineHeight:18}}>Foundation preview. Account sign-in, live tender feeds, AI analysis, billing and push notifications require backend configuration. Final bid submission remains with the authorized seller on the official portal.</Text>
 </ScrollView></SafeAreaView>;
}
